# Laptop Auto-Fire Host Software

This directory is the laptop-side half of the auto-fire upgrade. It performs
target detection, PID aiming, aim-box lock timing and fire gating, then sends
small ASCII commands over USB serial to the ESP32 firmware in
`../firmware/turret_controller/`. The ESP32 drives pan/tilt STS3215 servos, the
MG90S trigger servo and the blaster fire-enable module; see
`../firmware/README.md` for the wire protocol and safety state machine.

> **Verification status:** `turret_protocol.py`, `test_protocol.py`,
> `test_autoturret_logic.py` and `auto_turret.py` are pure Python and were
> syntax/unit tested here (7 protocol tests + 12 host-gating tests passed).
> OpenCV, pyserial, a camera and an ESP32 are **not installed/connected in this
> environment**, so the real camera/detection path, serial threads and live
> motion/firing have **not** been run. This is not hardware validation.

## Files

| File | Purpose |
|---|---|
| `auto_turret.py` | Runnable host: USB camera/HSV blob detector, PID pan/tilt aiming, lock dwell, fire gate, heartbeat thread, optional preview. |
| `turret_protocol.py` | Pure-standard-library checksum framing and reply parser shared by host/tests. |
| `test_protocol.py` | Unit tests for frame checksums, limits, status parsing and clamps. |
| `test_autoturret_logic.py` | Hardware-free tests of the lock/arm/fire/SAFE state machine using a fake detector/link/clock. |
| `requirements.txt` | `opencv-python`, `numpy`, `pyserial`. |

## Install

On the laptop, from the repository root:

```bash
python3 -m pip install -r software/requirements.txt
```

Python 3.9+ is required. `test_protocol.py` and `test_autoturret_logic.py` need
only the standard library and can be run before installing anything:

```bash
python3 software/test_protocol.py
python3 software/test_autoturret_logic.py
```

## Safe bring-up order

1. **Read `../docs/SAFETY.md` and `../docs/AUTOFIRE.md` first.** Keep darts and
   blaster power disconnected until the physical checks and bench tests pass.
2. **Dry-run without serial/hardware:** `python3 software/auto_turret.py
   --dry-run --camera 0 --preview`. It prints `[dry-run]` motion commands but
   never sends ARM/FIRE. Use this to adjust HSV thresholds and verify that the
   target box/centroid sits where expected.
3. **Camera aim only, no arm:** after flashing the firmware and testing
   GPIO26 LOW, E-stop and heartbeat loss, run `python3 software/auto_turret.py
   --port /dev/ttyACM0 --camera 0 --preview` **without** `--arm`. The turret
   tracks the target while remaining in `SAFE`. If pan or tilt moves the wrong
   way, flip `--pan-sign` and/or `--tilt-sign`; calibrate the servo direction
   constants in the firmware as well and confirm soft limits ±120°/±10°.
4. **Bench fire gate, trigger disconnected / blaster unpowered:** confirm
   `--arm` only reaches `ARMED` after a complete aim-box lock dwell, `FIRE`
   happens only when the target stays locked, target loss sends `SAFE` within
   one loop, and the shot limit/cooldown behave as expected.
5. **Only after all hardware/bench checks in `AUTOFIRE.md` and `SAFETY.md`**
   should the Bowden linkage and blaster power be connected for live testing.

Example real-port run (after all gates are closed):

```bash
python3 software/auto_turret.py --port /dev/ttyACM0 --camera 0 --arm
```

Use `--port COM5` on Windows. Close the Arduino Serial Monitor before running
the host; two programs cannot own the serial port at once.

## How detection, aiming and firing work

- **Detection (`Detector`):** converts each BGR frame to HSV, thresholds
  `--hsv-low`/`--hsv-high`, opens/closes a 5×5 elliptical kernel, takes the
  largest external contour with area ≥ `--min-area`, and uses its moments for
  the centroid. Defaults are an orange target (`5,120,80` to `25,255,255`).
  Adjust with a well-lit test target; avoid orange/brown background clutter and
  strong backlight. This is a single-target color tracker, not a classifier.
- **Aiming (`PID`):** normalised errors are
  `ex = (cx - W/2)/(W/2)` (positive = target right of centre) and
  `ey = (cy - H/2)/(H/2)` (positive = target below centre). PID outputs are
  angular rates clamped by `--max-pan-rate` (default 45°/s, under the
  firmware's 60°/s limit) and `--max-tilt-rate` (default 15°/s, under 20°/s).
  Host angles are clamped to ±120° pan / ±10° tilt and sent as `MOVE` at up to
  `--max-fps` (default 20 Hz). Mechanical direction is calibrated with
  `--pan-sign` and `--tilt-sign` (defaults +1 and −1) plus firmware
  `STS_PAN_SIGN`/`STS_TILT_SIGN`.
  - Positive pan is the host's "right" command; positive tilt is "up" in CAD.
  - Target on the right (`ex > 0`) increases pan when `--pan-sign +1`.
  - Target below centre (`ey > 0`) decreases tilt when `--tilt-sign -1`.
- **Lock:** a target must be present **and** inside the radial aim box
  (`hypot(ex, ey) ≤ --aim-radius`, default 0.15 in normalised half-frame units)
  continuously for `--lock-s` (default 0.6 s). Losing the target, leaving the
  aim box, a fault/E-stop/stale-telemetry event, or reaching the shot limit
  resets the lock as described below.
- **Fire gate (all conditions required):**
  - `--arm` was explicitly supplied (otherwise the host is permanently SAFE);
  - target present, inside the aim box, and lock dwell complete;
  - ESP32 `STATUS` is fresh (`≤ 0.6 s` old), `estop_ok=1`, state not `FAULT`;
  - `--max-shots-per-lock` not exhausted;
  - firmware state `SAFE` → host sends `ARM` (throttled); only after firmware
    reports `ARMED` does the host send `FIRE,<ms>`;
  - host enforces `--shot-cooldown` (default 0.8 s, longer than the firmware's
    250 ms release dwell); firmware additionally enforces 60–350 ms pulses and
    its own 250 ms release dwell.
  - After the last allowed shot the host lets that pulse finish
    (`--fire-ms + 50 ms` margin) before sending `SAFE`, then requires the target
    to leave/re-enter the aim box (or be lost and reacquired) for a fresh lock.
    Target loss, E-stop, fault or stale telemetry still sends `SAFE`
    immediately, aborting a pulse if necessary.
- **Heartbeat/watchdog:** a background thread sends `HB` every 100 ms **only
  while the main loop has updated its liveness timestamp within the last
  300 ms**. If vision/camera processing stalls or crashes, heartbeats stop and
  the ESP32 watchdog releases the trigger, turns fire-enable OFF and drops to
  SAFE after ≤300 ms without `HB` (roughly 0.6 s total from stall). The main
  loop also stops heartbeating on orderly exit; `SerialLink.close()` sends a
  final `SAFE`.
- **Faults:** the host never clears a firmware `FAULT` by arming. It sends
  `SAFE`; after the physical E-stop loop is closed and firmware returns SAFE,
  the target must complete a fresh lock dwell. Any serial read/write error
  raises out of the loop, triggers `force_safe()`, and terminates the host.

## Useful options

| Option | Default | Notes |
|---|---:|---|
| `--port` | none | Required unless `--dry-run`; e.g. `/dev/ttyACM0`, `COM5`. |
| `--baud` | 115200 | Must match ESP32 `Serial.begin(115200)`. |
| `--camera` | `0` | Camera index or recorded video path. |
| `--dry-run` | off | No serial link; simulates SAFE telemetry and logs commands. `--arm` is ignored. |
| `--arm` | off | Explicitly enables automatic ARM/FIRE gating. Never leave this on by default in a launcher. |
| `--preview` | off | Open annotated window; `q` quits. Needs display/GUI OpenCV. |
| `--hsv-low`, `--hsv-high` | `5,120,80` / `25,255,255` | OpenCV hue is 0–179; saturation/value 0–255. |
| `--min-area` | 300 px | Reject small color specks. |
| `--aim-radius` | 0.15 | Radial aim box half-size in normalised half-frame units. |
| `--lock-s` | 0.6 s | Continuous centered dwell before ARM. |
| `--fire-ms` | 120 ms | Trigger pull command; firmware accepts 60–350 ms. Calibrate after measuring the real trigger. |
| `--shot-cooldown` | 0.8 s | Minimum host interval between FIRE requests. |
| `--max-shots-per-lock` | 3 | 0 = unlimited (not recommended). Target must leave/re-enter aim box after limit. |
| `--pan-kp/ki/kd` | 40 / 2 / 3 | Rate PID (deg/s per normalised error). |
| `--tilt-kp/ki/kd` | 22 / 1 / 1.5 | Rate PID. |
| `--pan-sign`, `--tilt-sign` | +1, −1 | Flip after low-power direction check if needed. |

## Camera/aim calibration tips

- Mount the camera on the printed platform, lens toward +Y, and aim it along
  the blaster bore. The software does not know the camera's exact field of view
  or the blaster's ballistics; PID gains and aim radius only centre the target
  in the image. Mechanical/optical alignment and range calibration are
  physical tasks.
- Start with low rates (`--max-pan-rate 20 --max-tilt-rate 8`), a conservative
  aim radius (0.18–0.2) and optional `--shot-cooldown` larger than the servo
  settle time. Tighten only after observing stable tracking with no
  oscillation.
- If detection flickers on a good target, improve lighting or widen HSV first;
  do not defeat the lock dwell or target-loss SAFE gate.
- Keep the target print matte and distinct from the background. Avoid using
  this HSV filter on skin-toned/orange-brown backgrounds or reflective targets.

## Known limitations / open tests

- Host live camera, OpenCV drawing and pyserial thread paths are untested here.
- The host does not read back servo positions; telemetry angles are firmware
  commanded values. The STS3215 bus is write-only in this revision.
- First `MOVE` after boot initialises servo torque/goal at the commanded angle.
  The cradle must be physically near the 0,0 level pose before starting,
  otherwise the servos may jump to the commanded pose.
- There is no ballistic lead, target classification, multi-target tracking or
  auto-recovery from `FAULT`; these are intentional safety/simplicity limits.
- The software is inspired by ORCAS tracking ideas but is newly written for
  this turret; it does not copy ORCAS firmware and is not validated as a
  weapon-control system.
