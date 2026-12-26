# ESP32 Auto-Fire Controller Firmware

`turret_controller/turret_controller.ino` is the ESP32-side fire controller for the auto-fire upgrade. It is intentionally small and fail-safe-first: the laptop does vision/PID and asks for motion/fire, while the ESP32 enforces limits, heartbeat loss, pulse length, release dwell and the E-stop monitor.

> **Status:** source-complete, **not compiled or tested on hardware in this environment** (no Arduino/ESP32 toolchain or board here). Treat it as hardware-verification-gated until compiled, flashed and bench-tested with the trigger disconnected, darts removed and blaster power isolated. See `../docs/AUTOFIRE.md` and `../docs/SAFETY.md`.

## Hardware / pin map (ESP32-DevKitC-class)

| Signal | GPIO | Notes |
|---|---:|---|
| Trigger servo PWM (MG90S signal) | 13 | 50 Hz, 500–2500 µs. Servo power comes from a separate **fused 5 V BEC rated ≥2 A** (verify against your MG90S), **not** ESP32 3V3 or the USB 5 V pin. Common ground with ESP32. |
| Fire-enable output | 26 | Active-high by default (`FIRE_EN_ACTIVE_HIGH`). Drives the opto-isolated fire-enable module input, whose **load contact interrupts blaster drive power** (not the ESP32 itself). Add an external 10 kΩ pull-down for an active-high module so blaster power is off during reset/boot. For an active-low module set `FIRE_EN_ACTIVE_HIGH = false` and fit a pull-up; verify the safe boot level with a meter. |
| E-stop/arming loop monitor | 27 | `INPUT_PULLUP`; dry NC safety-loop contact to GND reads LOW when the loop is closed/healthy. **Monitor only — not the safety disconnect itself.** |
| Status LED | 2 | Onboard LED: solid SAFE, blink ARMED, fast blink FIRING, off FAULT. |
| STS3215 bus TX | 17 | Serial2 TX, 1,000,000 baud 8N1, via 3.3 V↔TTL half-duplex level shifter/buffer. |
| STS3215 bus RX | 16 | Serial2 RX. |
| STS3215 DE (TX enable) | 4 | Drives half-duplex buffer direction; goes LOW after transmit. |
| USB serial (laptop) | native USB | 115200 baud 8N1. |

### Power and load-side wiring requirements

- **Trigger servo power:** a separate 5 V UBEC/BEC (≥2 A continuous/stall margin; verify actual MG90S stall current) fed from the E-stop/contactor-switched turret battery bus (or another fuse-protected 5 V source that is removed by the safety loop). Do **not** power the trigger servo from ESP32 3V3, GPIO, or a laptop USB port. Tie grounds together.
- **Fire-enable load contact:** the opto-isolated module's output must switch the **blaster's battery-positive path** (an inline XT30/connector harness) via a contact/relay/MOSFET rated for the real blaster's DC voltage and stall/steady current. If the small module's contact rating is lower than the blaster load, use it to pilot a separate DC-rated relay/contactor/switch. Never run blaster current through ESP32 traces.
- **Independent E-stop removal:** the hardware E-stop NC loop must directly de-energize a DC-rated safety contactor/relay whose contacts remove power from the **turret servo bus, MG90S 5 V BEC and blaster supply** (including the blaster's own pack if separate). The GPIO27 monitor and GPIO26 fire-enable are secondary layers only. Verify the actual contact ratings and prove power removal under load. See `../docs/SAFETY.md` §5.

### STS3215 bus caveat

The STS3215 uses a half-duplex TTL bus at ~1 Mbaud. Do not connect 12 V to ESP32 pins. Use a 3.3 V-compatible half-duplex buffer/level shifter (74HC126/74HCT126-class or a verified servo-bus adapter) with common ground, and verify logic levels. The stock FE-URT-2 reference has a 4.8–12 V TTL side and is **not** compliant on a charged 3S pack without regulator/level verification. Configure both servos in Feetech software first: IDs 1 (pan) and 2 (tilt), 1 Mbaud, position mode, and conservative internal angle limits matching ±120° pan / ±10° tilt. Check the actual memory table for your servo batch; the firmware uses `Torque_Enable = 0x28`, `Goal_Position = 0x2A` (little-endian), 4096 counts/rev, zero at 2048. The bus is **write-only** in this revision (no position readback/ACK checking); STATUS angles are commanded values.

## Safety architecture implemented in firmware

1. **Boot/SAFE:** trigger release pulse is attached and written, fire-enable output is LOW, pan/tilt torque is disabled. The MG90S is powered from its 5 V BEC so it can actively hold the release position; on power-up before the ESP32 attaches PWM the servo can twitch, so start with the Bowden clevis/trigger disconnected.
2. **Hardware E-stop/arming loop:** if GPIO27 opens, firmware immediately enters `FAULT`, commands trigger release, drops fire-enable and rejects `MOVE`/`ARM`/`FIRE`. The physical E-stop/contactor must also cut turret servo bus, 5 V BEC and blaster power independently. After closing the loop, an explicit `SAFE` clears the latched fault; `ARM` does not.
3. **Heartbeat watchdog:** the host sends `HB` at 10 Hz. If no heartbeat for **300 ms** while ARMED/FIRING, firmware commands trigger release, disables fire-enable and enters `SAFE` (fault code 1); re-`ARM` is required. In SAFE, a new `MOVE` may resume aiming with fire still disabled.
4. **Fire pulse limits:** `FIRE` requires `60 ≤ ms ≤ 350`; firmware commands release automatically at pulse end and enforces a **250 ms minimum release dwell** before another shot. `ARM` does not reset the release timer, so it cannot bypass the dwell.
5. **Soft limits and slew:** `MOVE` clamps pan to ±120° and tilt to ±10°, then ramps pan at 60°/s and tilt at 20°/s. Servo-internal limits should be configured as a second layer. There are no hard stops in CAD.
6. **No automatic motion on boot / no motion in FAULT:** the first `MOVE` after boot initializes torque and writes the goal; the commissioning procedure requires the cradle to be physically at/near level 0,0 before that first command because there is no homing sensor or encoder readback. `MOVE` is rejected while `FAULT` is latched.

### Servo trigger fail-safe caveat

An MG90S/metal-gear servo is not a fail-safe actuator when unpowered: gear friction can hold the horn (and a pulled trigger) if its 5 V supply is lost mid-pull. This design mitigates that by keeping the servo powered in firmware SAFE so all software/heartbeat faults actively drive release, and by having the fire-enable module and E-stop/contactor remove **blaster power** independently. On E-stop/power loss the servo is unpowered, so you must still check the real blaster's trigger returns when power is removed; add a light return spring or use a spring-return solenoid if it can stay pulled. See `../docs/SAFETY.md` §6.

## Serial protocol (laptop ↔ ESP32)

Line-based ASCII, 115200 baud, `\n` or `\r\n` terminated. Host-to-ESP32 frame:

```
$<payload>*<XX>\n
```

`XX` = two uppercase hex digits = XOR of every byte in `<payload>` (not including `$` or `*`). Example heartbeat payload `HB`: `'H'^'B' = 0x0A`, so the line is `$HB*0A\n`.

| Command payload | Meaning / reply |
|---|---|
| `HB` | Heartbeat; no reply (host sends every 100 ms). |
| `SAFE` | Commands trigger release, fire-enable OFF, holds current pan/tilt goal, clears a non-E-stop latched fault; replies `ACK,SAFE`. Later `MOVE` commands are still accepted (tracking while disarmed). |
| `MOVE,<pan>,<tilt>` | Clamped target in degrees; initializes torque/goal on first call; replies `ACK,MOVE`. Rejected in `FAULT` with `ERR,4,FAULT`. |
| `ARM` | Requires healthy E-stop loop, fresh heartbeat, initialized motion and non-FAULT/non-FIRING state; enables fire-enable in ARMED; replies `ACK,ARM`. |
| `FIRE,<ms>` | Only in ARMED, healthy loop, after release dwell; replies `ACK,FIRE`; auto-releases at `ms`. |
| `STATUS` | Replies `STATUS` + `ACK,STATUS`. |
| anything else | `ERR,<code>,<detail>` |

ESP32-to-laptop frames use the same `$...*XX` checksum:

- `ACK,<CMD>`
- `ERR,<code>,<detail>` — codes: 1 heartbeat, 2 E-stop open, 3 bad argument/checksum/frame, 4 not armed (also `MOVE` in FAULT), 5 cooldown, 6 motion not initialised, 7 busy.
- `STATUS,<state>,<pan>,<tilt>,<trigger_us>,<fire_en>,<estop_ok>,<fault>,<uptime_ms>` at 5 Hz, where state is `SAFE/ARMED/FIRING/FAULT`, angles are the firmware's commanded angles, `trigger_us` is release/pull pulse, `fire_en` is 0/1, `estop_ok` is 1 when the loop is closed. These are **commanded/estimated** values, not encoder/readback.

Fault codes retained in STATUS: `0 none`, `1 heartbeat timeout`, `2 E-stop/arming loop open`, `3 bad argument/frame`, `4 not armed`, `5 release cooldown`, `6 motion not initialised`, `7 busy`. After an E-stop fault, close the physical loop and send `SAFE` before `ARM`.

## Build and flash

1. Arduino IDE 2.x or `arduino-cli` with the **esp32** board package (ESP32 Dev Module / DevKitC).
2. Install **ESP32Servo** by Kevin Harrington (Library Manager).
3. Open `turret_controller/turret_controller.ino`, select the board/port, and compile/upload. (Compilation is gated on a machine with the ESP32 toolchain; not performed here.)
4. Start with the trigger servo clevis/Bowden disconnected from the trigger and the **blaster power isolated/unpowered**:
   - confirm boot prints `# turret_controller boot: state=SAFE ...` and LED is solid;
   - confirm GPIO26 is LOW at boot (measure) and goes HIGH only after valid `ARM`; verify the fire-enable load contact is open in SAFE/FAULT and closed only in ARMED/FIRING (use a meter/test load, not the blaster);
   - confirm the MG90S 5 V BEC is present and within MG90S voltage/current ratings;
   - drive pan/tilt with small `MOVE` commands via `software/auto_turret.py` or a serial monitor, verify signs and soft limits; verify `MOVE` is rejected in `FAULT`;
   - verify heartbeat loss (stop `HB`) drops out of ARMED/FIRING within 300 ms, commands trigger release and cuts fire-enable;
   - verify opening the E-stop/arming loop causes `FAULT`, fire-enable LOW, trigger release, and physical contactor removes servo/blaster/BEC power;
   - only then connect the trigger linkage, calibrate `TRIGGER_RELEASE_US`/`TRIGGER_PULL_US` with the real blaster and trigger, and test with the blaster unpowered/darts removed.

### Calibration constants to verify

- `TRIGGER_RELEASE_US` (default 1150) and `TRIGGER_PULL_US` (default 1850): move only enough to take up Bowden slack and pull the trigger fully; never stall the servo. Verify trigger fully returns at save/release and with power removed.
- `STS_PAN_SIGN`, `STS_TILT_SIGN`, `STS_PAN_ZERO_TICKS`, `STS_TILT_ZERO_TICKS`: verify direction/level with `MOVE` tests; match host `--pan-sign`/`--tilt-sign`.
- `PAN_LIMIT_DEG = 120`, `TILT_LIMIT_DEG = 10`: match CAD/software; reduce pan if your cable loop needs less.
- `FIRE_EN_ACTIVE_HIGH`: match the opto-isolated board input and its reset/boot fail-safe pull resistor; default active-high with external pull-down.
- `ESTOP_CLOSED_LEVEL`: default LOW for NC contact to GND with pull-up; verify with meter.

## Safety before live use

Read `../docs/SAFETY.md` and `../docs/AUTOFIRE.md`. Do not depend on firmware for E-stop: the physical E-stop/contactor must interrupt power to the turret servo bus, trigger-servo BEC and blaster. Start every session SAFE, unload darts when testing, keep the muzzle on target/backstop, and never leave the turret armed or powered unattended.
