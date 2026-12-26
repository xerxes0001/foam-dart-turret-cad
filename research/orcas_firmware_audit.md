# ORCAS Firmware Audit (r1)

Source: `/tmp/opencode/ORCAS/Firmware` (public ORCAS airsoft turret, STM32F103R8Tx).
Method: read every non-vendor application file in full; counted and sampled vendor
HAL/CMSIS (headers/copyrights/markers — no disassembly of `.bin`). Line refs are
`Firmware/Core/..., file:line` unless noted. FW string: `"ORCAS_20251116 "` (15 ch)
`Core/Inc/main.h:50`.

## 1. File inventory / accounting (93 files total)

| Group | Count | Contents |
|---|---|---|
| `Core/Inc` | 11 | `main.h` (123), `stm32f1xx_hal_conf.h` (391), `stm32f1xx_it.h` (73), `uart_cmds_handle.h` (64), `error_code.h` (23), `fire_ctrl_utils.h` (30), `orientation_ctrl_utils.h` (23), `tof_sensors_ctrl_utils.h` (21), sensor hdrs `mma845x.h`/`gy_tof10m.h`/`gy_us42v2.h` (14–16 ea) |
| `Core/Src` | 13 | `main.c` (622), `orientation_ctrl_utils.c` (611), `fire_ctrl_utils.c` (335), `tof_sensors_ctrl_utils.c` (300), `uart_cmds_handle.c` (265), `stm32f1xx_it.c` (263), `stm32f1xx_hal_msp.c` (374), `mma845x.c` (87), `gy_tof10m.c` (70), `gy_us42v2.c` (48), + CubeMX boilerplate `system_stm32f1xx.c` (406), `syscalls.c` (159), `sysmem.c` (80) |
| `Core/Startup` | 1 | `startup_stm32f103r8tx.s` (364) — stock ST vector table/`Reset_Handler`→`SystemInit`→`.data/.bss`→`main` |
| Project root | 6 | `ORCAS.ioc` (247), `STM32F103R8TX_FLASH.ld` (175), `.cproject` (518), `.mxproject` (25), `.project` (33), `Turret_2025 Debug.launch` (85) |
| `bin/` | 5 | see below |
| `Drivers/` (vendor) | 57 | CMSIS 24 + HAL 33, see §1.1 |

All application `.c/.h` above were read completely for this audit.

### 1.1 Vendor HAL/CMSIS — stock confirmation

- CMSIS (24): `Drivers/CMSIS/Include/` 21 core headers (`core_cm3.h`, `cmsis_*.h`,
  `mpu_*.h`, …) + `Device/ST/STM32F1xx/Include/` 3 (`stm32f103xb.h`, `stm32f1xx.h`,
  `system_stm32f1xx.h`).
- HAL (33): `Drivers/STM32F1xx_HAL_Driver/Inc/` 17 + `Legacy/stm32_hal_legacy.h`
  + `Src/` 15 (`hal_{gpio,i2c,tim,uart,rcc,flash,pwr,dma,exti,cortex,…}.c`).
- Checks: every sampled file carries unmodified ST (2016–2019) / ARM copyright
  banners; `grep USER CODE` over all HAL/CMSIS sources returned **no hits**;
  `grep -r "yuchung|ORCAS" Drivers/` returned **0 hits**. Tree matches the CubeMX
  package named in `ORCAS.ioc`: `STM32Cube FW_F1 V1.8.6`, MCU `STM32F103R(8-B)Tx`
  LQFP64, MxCube 6.1.2. Conclusion: stock generated vendor code, no app patches.
- `Core/Src/system_stm32f1xx.c` is the CubeMX-copied CMSIS system file (stock,
  `SystemCoreClock=8000000` default); `syscalls.c`/`sysmem.c` are stock newlib stubs.
- `stm32f1xx_hal_conf.h:47-77` enables only GPIO/I2C/TIM/UART (+CORTEX/DMA/FLASH/
  EXTI/PWR/RCC plumbing).

### 1.2 Binaries (`Firmware/bin/`, not disassembled)

All are raw STM32F103 flash images (64 KiB Flash / 20 KiB RAM per
`STM32F103R8TX_FLASH.ld:39-40`): word0 = SP `0x20005000` (top of 20 K RAM),
word1 = odd Thumb reset addr in `0x0800xxxx`; each contains the `ORCAS_20251116`
string. Sizes map to the `.cproject` build configs (postbuild `cp` steps):

| File | Bytes | Build config (`.cproject`) |
|---|---|---|
| `ORCAS.bin` | 34,476 | **Debug** — all modules on: `FIRE_CTRL, TILT_CTRL, PAN_CTRL, TOF_SENSORS_CTRL` (`.cproject:41-44`) |
| `ORCAS_Orientation_Test.bin` | 32,716 | Orientation_Test (`PAN_CTRL+TILT_CTRL` only) |
| `ORCAS_TOF_Sensors_Test.bin` | 26,180 | TOF_Sensors_Test (`TOF_SENSORS_CTRL` only) |
| `ORCAS_Fire_Ctrl_Test.bin` | 25,796 | Fire_Ctrl_Test (`FIRE_CTRL` only) |
| `ORCAS_Serial_Test.bin` | 24,780 | Serial_Test (none — IDs suffixed `_` to disable `#ifdef`s) |

Release config defines no `*_CTRL` macros, so it builds a stub (orientation called
but pan/tilt bodies compiled out) — **Debug is the real full firmware**. Module
gating is compile-time `#ifdef` throughout (`main.c:115-121,497-533`).

### 1.3 Project files

- `ORCAS.ioc`: pin map (34 pins), TIM2/TIM3/USART1/I2C1/I2C2, NVIC priorities 1
  (EXTI/TIM2) / 0 (USART1, SysTick). HSE pins PD0/PD1 are configured in CubeMX but
  **not used** — runtime clock is HSI (see §2).
- `.ld`: stock CubeIDE script, heap `0x200`, stack `0x400` (`:33-34`).
- `.project`/`.mxproject`/`.launch`: stock STM32CubeIDE/STLink-SWD launch config.

## 2. Architecture: init, clocks, main loop

Init order (`main.c:92-121`): `HAL_Init()` → `SystemClock_Config()` →
`MX_GPIO/USART1/TIM2/TIM3/I2C1/I2C2` → `HAL_TIM_Base_Start_IT(TIM2)` →
`HAL_UART_Receive_IT(1 byte)` → `tof_sensors_init()`* → `fire_ctrl_init()`* →
`orientation_ctrl_init()` (* = `#ifdef`). **Homing inside the init calls blocks the
main loop** (busy step loops + `HAL_Delay`); interrupts still fire but periodic
routines don't run until init finishes.

Clocks (`main.c:166-186`): **HSI 8 MHz direct SYSCLK, PLL off**, all dividers /1,
`FLASH_LATENCY_0`. Consequences: UART baud and both timers derive from the
uncalibrated-ish internal RC (±% tolerance), 0.4 % extra from ARR off-by-one below.

Scheduler: TIM2 `Prescaler=7, Period=250` (`main.c:276-278`) → 1 MHz tick,
251 µs nominal-250 µs interrupt. `HAL_TIM_PeriodElapsedCallback` (`main.c:489-515`)
accumulates `global_timer_count_us` (wraps at 10,000) and sets dispatch flags:
UART handling every 10 ms, fire every `FIRE_CTRL_ROUTINES_MIN_PERIOD_US=1000`,
orientation every `ORIENTATION_CTRL_ROUTINES_MIN_PERIOD_US=250`
(`orientation_ctrl_utils.h:15`), ToF/radar every `TOF_SENSORS_ROUTINES_MIN_PERIOD_US=500`
(`tof_sensors_ctrl_utils.h:15`). Main loop (`main.c:127-144`) is a flag poll —
no RTOS, no priorities beyond NVIC. HAL init failure → `Error_Handler`:
IRQs off, infinite loop (`main.c:594-602`).

Peripherals: USART1 **9600 8N1** (`main.c:385-391`); I2C1+I2C2 **100 kHz**,
7-bit (`main.c:205,239`); TIM3 PWM prescaler 7/period 100 ⇒ 1 MHz/101 ≈ **9.9 kHz**
(`main.c:322-324`).

## 3. Pan / tilt / radar steppers

All motion is STEP/DIR into external driver boards from this MCU — there are **no
motor-driver enable pins for pan/tilt** (they presumably hold torque always) and
**no microstepping configured in firmware** (driver DIP switches; firmware only
sees total steps/rev). Pins (`Core/Inc/main.h:75-101`, `.ioc` agrees):

| Axis | STEP | DIR | Origin/endstop | Sleep |
|---|---|---|---|---|
| Pan | PC12 | PD2 | PC6, falling, pull-up (`EXTI9_5`) | — |
| Tilt | PB3 | PB4 | none (accelerometer, §5) | — |
| Radar | PC10 | PC11 | PA15, falling, pull-up (`EXTI15_10`) | PA8 |
| Feeder | PB5 | PC13 | — | PC8 |

### 3.1 Homing / calibration (at boot only, blocking)

- **Pan** (`orientation_ctrl_utils.c:157-229`): DIR=RESET. Leave-origin burst
  (100 steps, busy-delay ~400-cycle halves) → slow search counting `i` until the
  origin switch re-triggers → `pan_steps_per_round=i`,
  `pan_angle_per_step=360/i` (`:206-208`), timeout 10,000 steps ⇒
  `ERR__PAN_MOTOR_STEP_INIT_FAIL (0x13)`. EXTI ISR re-zeroes
  `curr_pan_angle_in_steps` when crossing origin while driving CW (`:393-402`).
  ⚠ The counted span excludes the 100-step overshoot burst and depends on switch
  width/hysteresis; no sanity check vs expected steps/rev.
- **Tilt** (`:232-268`): no switch. MMA8451 accelerometer fitted on I2C2;
  100 steps up, `tilt_angle_per_step = |Δangle|/100` (`:260`), absolute zero =
  `ACCELEROMETER_ROTATE_ANGLE=120` (`:29`, applied `:493`). Steps-from-level
  seeded from accel reading (`:267`).
- **Radar** (`tof_sensors_ctrl_utils.c:48-132`): same two-search pattern as pan
  (500-step bursts, 300-cycle halves, 10,000 limit) ⇒ `radar_steps_per_round`,
  `radar_angle_per_step`; then `gy_tof10m__init()` on I2C1. ISR zeroes
  `curr_radar_steps`; a queued disable only takes effect at origin (`:230-241`).

Fallback constants if only one axis compiled (`orientation_ctrl_utils.c:76-78`):
`pan_steps_per_round=8009`, `pan_angle_per_step=0.045°` (360/8009=0.04495),
`tilt_angle_per_step=0.104°` (≈3462 steps/rev). These imply the as-built
gearing+microstepping product; firmware cannot separate motor steps, microsteps
and gear ratio.

### 3.2 Speed / acceleration (state machine `pan_tilt_ctrl`, `:499-611`)

States STOP→ACC→CONST→DEC (+TURN_AROUND retarget). Half-periods are counted in
250 µs TIM2 ticks from lookup tables; one step = 2 half-periods.

- Pan fallback table `PAN_ACC_DEC_STEPS=148`, values 2…10 (`:80-91`) ⇒
  200→**1000 steps/s** ⇒ at 0.045°/step max ≈ **45 °/s**.
- Tilt table `TILT_ACC_DEC_STEPS=64`, values 5…24 (`:92-114`) ⇒ 83→**400 steps/s**
  ⇒ at 0.104°/step max ≈ **41.6 °/s**.
- Full build (pan+tilt defined) *generates* smoothstep (`t²(3−2t)`) tables
  (`motor_handles_init`, `:404-482`): `half_period_max = min×5`, tilt min starts
  at `TILT_ACC_DEC_HALF_PERIOD_MIN=5` and rises until pan min ≥
  `PAN_ACC_DEC_HALF_PERIOD_MIN=2`; tilt accel steps 64 (reduced until pan ≤256).
  Same endpoints as fallback. Radar/feeder have **no ramping** (constant rate).

### 3.3 Travel limits & reported angle

- Pan: **unlimited continuous rotation**, wraps modulo steps/rev; reported
  wrapped to −180…+180 (`:299-300`). Commands are **relative deltas**
  (`int16°×10`), converted `steps=|deg/angle_per_step|` (`:313-320`), ≤`uint16`.
- Tilt: hard software endstops **`TILT_UP_ENDSTOP_ANGLE=40`°,
  `TILT_DOWN_ENDSTOP_ANGLE=−15`°** (`:30-31`, relative accel zero). Requests past
  a limit are clamped; further motion at the limit ⇒ `ERR__TILT_ENDSTOP_REACHED
  (0x12)` (`:332-352`). 55° total elevation travel.
- Mid-motion retarget: same-direction replaces remaining steps; opposite
  direction enters TURN_AROUND (decelerate, then queued steps) (`:547-555,589-596`).

## 4. Fire control, feeder, tracer, safety, LEDs/PWM

Files `Core/Src/fire_ctrl_utils.c`, `fire_ctrl_utils.h`. Periodic: 1 ms tick,
group-1 (AEG/tracer/safety) every 10 ms, group-2 (feeder) every 1 ms (`:13-15,142-158`).

- **AEG motor**: TIM3 CH1 → PA6 (`fire_ctrl_utils.c:49`), PWM duty% directly as
  `Pulse` (0–100 of 101). Defaults semi=auto=**60** (`:29-30`); set via
  `0x04` (1–100 accepted, 0 ignored). Semi vs auto: `fire_count==1` ⇒ semi duty,
  `>1` ⇒ auto duty (`:191-195`) — a burst's last round drops to semi duty.
  State machine READY→PULLING_PISTON→(piston endstop)→RELEASING_PISTON (`:19-22`):
  piston switch PC7 falling (`:160-184`) must arrive after
  `AEG_MOTOR_ON_DEBOUNCE_TIMEOUT_MS=20` (`:25`); **pull timeout 500 ms**
  (`AEG_PISTON_PULLING_TIMEOUT_MS`, `:24`) ⇒ motor off, count cleared,
  `STATUS__PULLING_PISTON_TIMEOUT`/`ERR__AEG_PISTON_PULLING_TIMEOUT (0x30)`.
  Release dwell `aeg_piston_released_timeout_ms` default **100 ms**, settable
  `byte×10` = 0–2550 ms via `0x04` (`:26,94`) — this dwell caps cyclic rate.
- **Feeder stepper**: STEP PB5 / DIR PC13 / SLEEP PC8. Toggled every 1 ms ⇒
  **500 steps/s** (`:301-333`); wake delay `AMMO_FEEDER_WAKEUP_DELAY_US=1000`.
  `AMMO_FEERER_MOTOR_STEPS_PER_SHOT_DEFAULT=220` (`:42`) ⇒ ~0.44 s/shot feed.
  Each completed shot adds steps_per_shot in the piston ISR (`:179`); DIR RESET=CW
  load, SET=CCW unload (`:40-41`). Config `byte×10` steps via `0x06` (`:107`).
- **Tracer LED**: TIM3 CH2 → PA7, set 100 % on release, held
  `AEG_TRACER_DIMMING_DELAY_MS=100` (`:34`), then −2 per 10 ms when idle
  (`:243-262`).
- **Searchlight / targeting LED**: TIM3 CH4 → PB1, duty 0–100 via `0x10`
  (`:122-135`). **Red dot**: PB0 GPIO. **LED_D1/D2** (PB9/PB8): set once at boot
  (`main.c:431`), never driven again — dead pins in firmware.
- **Safety**: boot state `fire_ctrl_status=STATUS__SAFETY_EN (0x01)` (`:17`) —
  default-safe. `0x05` with param 1 engages (clears `fire_count`); any other value
  releases (`:97-105`). Motor only runs when safety bit clear (`:188`). While
  engaged with a queued count, red dot flashes (half-period
  `RED_DOT_FLASH_HALF_PERIOD_MS=50`, `:37`) and the queue **drains one count per
  300 ms** — i.e. engaging safety vomits the queue as flashing instead of firing
  (`aeg_safety_ctrl`, `:264-294`); released ⇒ red dot solid on. There is **no
  hardware interlock, trigger input, or UART-loss failsafe** — safety is purely a
  host-command bit; the 1 s UART watchdog (`uart_cmds_handle.c:47,253-264`) only
  resyncs framing, it does not stop motors or firing.

Status byte (`fire_ctrl_utils.h:20-27`): `0x01` SAFETY_EN, `0x02` AEG_MOTOR_EN,
`0x04` PULLING_PISTON_TIMEOUT, `0x08` RED_DOT_EN, `0x10` FEEDER_DIR (CCW),
`0x20` FEEDER_STEP, `0x40` TARGETING_LED_PWM_UPDATED (defined, never set),
`0x80` TARGETING_LED_EN.

## 5. Sensors

| Sensor | Bus/addr | Config / scaling |
|---|---|---|
| MMA8451 IMU (I2C2) | `0x38` (`mma845x.c:13`) | ±2 g, ODR 6.25 Hz (`:24,63`), timeout 10 ms; XYZ 14-bit÷4 (`:79-81`). Tilt = `atan2(x,y)` deg −120 (`orientation_ctrl_utils.c:491-493`), refreshed every **200 ms** (`:22,372-378`); comm fail ⇒ I2C bus-clear recovery (`main.c:535-587`) |
| GY-TOF10M ToF (I2C1) | `0xA4` (`gy_tof10m.c:13`) | 10 Hz continuous (`:36,39`); range mm from regs 0x08/09 (`:64`). Aiming distance byte = `(range/10)/4` = mm/40, uint8 saturates ~10.2 m (`tof_sensors_ctrl_utils.c:292`) |
| GY-US42V2 ultrasonic (I2C1) | `0xE0` (`gy_us42v2.c:13`) | SRF02-style, cmd `0x51`=cm (`:17,27`); read every 100 ms while radar runs; stored `range/4` (cm/4) into 36×10° sectors (`:273`) |

Radar: stepper toggles every 500 µs ⇒ **1000 steps/s constant** (`:243-259`);
sector angle = radar steps + pan steps + offset (`:270-273`); zero sectors are
neighbour-interpolated on read (`:181-183`). Offset config `int8 sector ×10°`,
accepted −17…+18 (`:162-163`). ToF status bits `0x01` RADAR_EN, `0x02`
DISABLE_DISPATCHED, `0x04` STEP_HIGH, `0x08` US42_COMM_FAIL, `0x10/0x20`
TOF10M_INIT/COMM_FAIL (`:24-29`).

## 6. Serial protocol (USART1, 9600 8N1)

Binary framing, byte-at-a-time RX interrupt state machine
(`uart_cmds_handle.c:52-242`): `[0x5A header][code][params…][checksum]`,
checksum = modulo-256 sum of all preceding bytes. ACK:
`[0x5A][result/error][params…][checksum]`; SET ACKs carry **no params**, GET ACKs
carry the lengths below. Invalid code ⇒ `ERR 0x01`, bad checksum ⇒ `ERR 0x02`,
sent immediately (`:103-114,223-234`). Framing watchdog 1000 ms resyncs to header.
TX via `HAL_UART_Transmit_IT` with no completion queue — pipelined host commands
can collide/truncate. RX/TX buffers 32/64 B.

| Code | Name | Req params | Ack params | Payload semantics |
|---|---|---|---|---|
| 0x01 | GET_FW_VER | 0 | 15 | ASCII `ORCAS_20251116 ` |
| 0x02 | GET_FIRE_CTRL_STATUS | 0 | 1 | fire status byte (§4) |
| 0x03 | SET_FIRE_COUNT | 1 | 0 | `fire_count` u8: 1=semi, >1=auto burst; live timeout flag returned as ERR 0x30 but count still set |
| 0x04 | SET_FIRE_CTRL_CONFIG | 3 | 0 | [semi duty 1–100, auto duty 1–100, release-timeout = byte×10 ms] |
| 0x05 | SET_FIRE_SAFETY | 1 | 0 | 1=engage (+clear count), else release |
| 0x06 | SET_AMMO_FEEDER_CONFIG | 1 | 0 | steps/shot = byte×10 (ACK byte only zero from memset) |
| 0x07 | SET_AMMO_FEEDING | 3 | 0 | [dir 0=CW load/1=CCW unload, steps remaining u16 BE] |
| 0x08 | GET_PAN_TILT_STEP_ANGLE | 0 | 4 | pan,tilt milli-deg/step, i16 BE ×1000 |
| 0x09 | GET_PAN_TILT_CURR_ANGLE | 0 | 4 | pan (wrapped ±180), tilt, i16 BE ×10 |
| 0x0A | SET_PAN_TILT_ROTATE_ANGLE | 4 | 0 | **relative** pan,tilt deltas i16 BE ×10° |
| 0x0B | GET_TOF_SENSORS_CTRL_STATUS | 0 | 1 | ToF/radar status byte (§5) |
| 0x0C | SET_RADAR_EN | 1 | 0 | bit0=1 start+clear sectors, 0=stop at origin |
| 0x0D | SET_RADAR_CONFIG | 1 | 0 | sector offset i8 ×10° (−170…+180) |
| 0x0E | GET_RADAR_RANGING | 0 | 36 | 36 sector bytes, cm/4, neighbour-filled |
| 0x0F | GET_AIMING_DISTANCE | 0 | 1 | ToF mm/40 |
| 0x10 | SET_SEARCHLIGHT_PWM | 1 | 0 | targeting LED duty 0–100 |

Error/result codes (`error_code.h:11-21` + `uart_cmds_handle.h:58`): `0x00`
SUCCESS, `0x01` invalid code, `0x02` checksum, `0x10` MMA845X comm, `0x11` tilt
init, `0x12` tilt endstop, `0x13` pan init, `0x20` radar init, `0x21` GY-US42
comm, `0x22` GY-TOF10M init, `0x23` GY-TOF10M comm, `0x30` piston timeout.
Note some error ACKs still contain params (current angle, ranging, aiming).

## 7. Adaptation notes for our 12 V foam-dart turret (ESP32 + 2× STS3215)

**Adopt (concepts):**
- Boot-default safety engaged + clear-queued-motion on engage (ORCAS `fire_ctrl:17,99`)
  — reimplement around servo torque-enable / blaster power, not a software bit alone.
- Explicit tilt travel window with clamp + error at limit (ORCAS +40/−15° pattern):
  set ours from CAD hard stops minus margin, enforce in both ESP32 and STS3215
  internal angle limits (defence in depth).
- Relative-degree move API + readback of step-angle/position
  (`0x08/0x09/0x0A`) maps well to STS3215 absolute `Goal_Position`/`Present_Position`
  (4,096 steps/rev ≈ 0.088°/count pan/tilt class — verify against chosen gearing);
  prefer **absolute clamped targets** over ORCAS relative-only deltas.
- Header+cmd+params+checksum ACK protocol shape; keep laptop-host authority.
- Sector-scan idea (36×10°) if a future ranging fit is wanted — at 0.5–1 s/rev
  ours would be far faster than US42 polling.

**Explicitly avoid / do not copy:**
- STEP/DIR stepper stack, lookup accel tables, origin-switch busy homing, and the
  TIM2-tick scheduler — STS3215 bus servos give encoder position, sync-write
  multi-servo moves, speed/accel registers and alarms natively; homing = encoder
  index/present-position learn, non-blocking.
- All AEG/airsoft mechanics: piston endstop state machine, 500 ms pull timeout,
  feeder stepper, tracer, semi/auto duty. Our blaster is a stock motorised foam
  blaster with **no automated trigger in the component list** — no fire-count
  semantics; any rev/feed enable must be a separate deliberate interlock decision.
- ORCAS safety gaps: no UART-loss failsafe, no hardware e-stop, pan/tilt drivers
  always energised, homing blocks comms. Ours needs host-heartbeat timeout →
  servos hold/relax + blaster power cut, independent of the laptop.
- 9600 baud + byte-sum checksum + unqueued IT transmits: use ≥115200 (or lower
  only if STS3215 bus requires; that bus is separate from laptop link) with CRC.
- HSI-clock timing assumptions and the 251 µs ARR off-by-one; ESP32 hardware
  timers/encoder timestamps make this moot.

## 8. Gaps, risks, assumptions

- Driver part numbers, microstep DIP settings, gear ratios, switch geometry and
  motor currents are **not in firmware** — steps/rev are measured at runtime, so
  the audit cannot attribute 8009 steps/rev to a specific configuration.
- Units of ToF/US42 forwarded bytes (`mm/40`, `cm/4`) are inferred from scaling
  code; sensor datasheets were not re-verified here. GY-TOF read omits the register
  pointer write (commented `gy_tof10m.c:53-54`) and assumes power-on register dump.
- Latent bugs noted (not fixed, repo untouched): stale-`ret` checks after
  `get_tilt_angle` in tilt calibration (`orientation_ctrl_utils.c:242,257`);
  radar sector index 36 possible when `angle==360` (`tof_sensors_ctrl_utils.c:272-273`,
  check is `>360`); TURN_AROUND index direction (`orientation_ctrl_utils.c:591`);
  `SET_AMMO_FEEDER_CONFIG` never writes the ACK code (`fire_ctrl_utils.c:106-108`).
- Release build config is non-functional as a product build (no `*_CTRL` defines);
  shipped `ORCAS.bin` corresponds to Debug.
- Schematic (`Hardware/`, PDF) and host `Software/` are covered by other workers;
  pin assignments here were cross-checked only against `.ioc`/`main.h`.
