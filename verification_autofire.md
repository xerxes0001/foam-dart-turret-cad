# Auto-Fire Upgrade Verification Summary

Date: 2026-12-26. Scope: **self-check of the auto-fire upgrade** (CAD rebuild/static checks and hardware-free software tests) plus explicit status of firmware/live/hardware verification. This is **not** an independent audit; the independent audits in this repository predate the auto-fire upgrade and are explicitly scoped below.

## 1. CAD build and collision self-checks (passed)

Commands run from the repository root:

```bash
python3 cad/build.py
python3 cad/check_static.py
```

`cad/build.py` completed successfully:

- 10 unique printed parts / 13 printed instances, all valid BREP, all watertight/winding-consistent STLs, all fit a 220 × 220 × 250 mm bed.
- 18 reference envelopes (including the new `REF_trigger_servo_MG90S` and `REF_fire_enable_module_envelope`).
- Static envelope at tilt 0°: **200.12 × 222.06 × 294.53 mm** (X × Y × Z, padded OCC bbox); hard limit 250 × 250 × 300 mm passed.
- Tilt sweep: **200.12 × 245.31 × 295.64 mm** at −10°, static 200.12 × 222.06 × 294.53 mm at 0°, **200.12 × 245.31 × 293.90 mm** at +10°; hard limit passed.
- Moving-vs-static overlap check at −10°, 0°, +10°: **0 flagged overlaps > 2 mm³**, max overlap 0.00 mm³.
- Trigger servo is included in the tilting moving group in `cad/build.py`; the fire-enable reference envelope is included in the static shape set.

Auto-fire-specific check values in `verification.json`:

| Check | Result |
|---|---:|
| Trigger shelf to tilt servo envelope clearance | 30.13 mm |
| Trigger shelf aft edge to swept yoke cheek reference | 8.5 mm |
| Trigger servo axis shaft-tip Z | 174.0 mm |
| Trigger servo X maximum | 57.0 mm |
| Trigger servo body to blaster X gap | 8.1 mm |
| `cradle_frame` print dimensions (X × Y × Z) | 87.4 × 188.0 × 175.0 mm |
| `cradle_frame` solid volume | 158,292.6 mm³ |
| Total printed solid volume (all instances) | ≈986,434 mm³ (≈1.25 kg solid at 1.27 g/cm³) |

`cad/check_static.py` completed successfully (`static_collision_report.json`):

```json
{
  "threshold_mm3": 2.0,
  "shape_count": 31,
  "bbox_overlap_pairs_checked": 46,
  "flagged_count": 0,
  "error_count": 0,
  "passed": true
}
```

## 2. Software tests (passed)

Hardware-free commands run:

```bash
python3 -m py_compile software/auto_turret.py software/turret_protocol.py software/test_protocol.py software/test_autoturret_logic.py
python3 software/test_protocol.py
python3 software/test_autoturret_logic.py
python3 software/auto_turret.py --help
```

Results:

- `software/test_protocol.py`: **7/7 tests passed** — checksum/framing round-trip and malformed rejection, `HB` frame matches `$HB*0A`, clamp limits ±120°/±10°, FIRE 60–350 ms limits, NaN `MOVE` rejection, `STATUS` parse, parser error replies.
- `software/test_autoturret_logic.py`: **12/12 tests passed** — hardware-free fake clock/detector/link tests of the host fire-gate state machine:
  1. no `--arm` never arms/fires;
  2. aim-box lock dwell then ARM then FIRE (and pre-dwell SAFE does not reset the lock timer);
  3. shot cooldown blocks an early second FIRE;
  4. target loss sends SAFE and requires a full new lock;
  5. target outside aim box tracks/aims but never fires;
  6. host pan/tilt clamps to ±120°/±10°;
  7. open E-stop forces SAFE/resets lock and requires fresh lock after closing;
  8. stale telemetry forces SAFE/resets lock;
  9. firmware FAULT resets lock and requires fresh lock;
  10. max-shots finishes the final pulse before SAFE and requires reacquire;
  11. link error raises;
  12. dry-run without serial link never arms.
- `py_compile` and `--help` succeeded.

**Not tested by these tests:** OpenCV camera capture/HSV detection with real images, pyserial `SerialLink` reader/heartbeat threads, serial timing, real PID response on the turret, GUI preview, or any hardware. OpenCV and pyserial are not installed in this environment; `auto_turret.py` was only exercised with a fake detector/link/clock.

## 3. Firmware verification status (not tested)

- `firmware/turret_controller/turret_controller.ino` is **source-complete but not compiled, flashed or bench-tested** here: no Arduino ESP32 toolchain/board is available.
- Reviewed by source inspection only: boot SAFE, trigger release/fire-enable off, `SAFE`/`ARM`/`FIRE`/`MOVE` handlers, E-stop monitor latching, heartbeat timeout, pulse limits, release dwell, soft limits/slew, first-MOVE init, and rejection of `MOVE` in `FAULT`.
- No claim of firmware correctness, timing, servo-bus compatibility or safe behavior on hardware is made until Stage 2/3/4 commissioning in `docs/AUTOFIRE.md` is completed.

## 4. Hardware / physical verification gates (open)

The following are **not closed** by this self-check and must be closed before live firing:

1. **Firmware:** compile with ESP32 core + ESP32Servo, flash, verify boot GPIO26 LOW/fire-enable load contact open, serial protocol, heartbeat loss, E-stop FAULT, pulse/dwell limits, `MOVE` rejection in FAULT, STS3215 IDs/baud/limits/level shifting.
2. **Host live path:** install OpenCV/pyserial and camera on the laptop, test detection/aiming/preview, heartbeat thread behavior under camera stall, serial error/fault recovery with no blaster connected.
3. **Trigger/blaster geometry:** caliper-measure Worker Nightingale 1.0 (body/trigger/guard/grip/magazine/rails) and MG90S (body, ears, ear-hole pitch, shaft/horn/wire exit); verify cutout 23.2 × 12.8 and ear holes Ø2.4 @ 27.5; verify trigger guard anchor location (only estimated near y ≈ 0, z ≈ 183); check full tilt ±10°/pan ±120° hand sweep for Bowden/horn/clevis/servo cable clearance; verify trigger pull force/travel and full release.
4. **Trigger fail-safe:** with blaster unpowered, remove MG90S 5 V power mid-pull and confirm trigger returns: add a light return spring or use a spring-return solenoid if it sticks. Verify no re-arm/trigger-fire on power restoration.
5. **Electrical ratings:** verify DC-rated E-stop/contactor cuts turret servo bus, 5 V BEC and blaster supply (including separate blaster pack positive); verify fire-enable module/relay contact rating for blaster current/voltage and boot/reset state; verify inline XT30 harness, fuse/current measurements including MG90S stall, BEC thermal/location; mounting of BEC/relay (not modeled in CAD).
6. **Physical fit:** verify generic fire-enable envelope and 5 V BEC/relay placement in base, trigger servo bracket print tolerance/supports and hardware, M2 fastener length, and clearances against real parts. Re-run `cad/build.py` and `cad/check_static.py` after any dimension changes.

## 5. Relationship to the independent audits

- `verification_independent_final.md` and `verification_independent_geometry.md` are independent audits of the **pre-auto-fire manual-firing package** at commit `3f7cdc5`. Their verdicts, shape counts (29/40 pairs) and findings remain historical records; they do **not** cover the integrated trigger bracket, MG90S envelope, fire-enable module, firmware or software.
- The prior dense/combined pan+tilt envelope audit in those files was on the pre-upgrade moving shapes. The new trigger shelf/body/horn corners lie at radial distance ≈82.7 mm or less from the pan axis (below the prior 124.27 mm max radius / 125 mm target) and Z ≤ 174 mm, so the added hardware is not expected to enlarge the combined envelope; this is a geometry observation from the current parameters, not a fresh independent dense/combined audit. Current `cad/build.py` checks only tilt endpoints and static collinearity.
- The historical research files (`research/`) also predate the auto-fire upgrade where they state manual firing/no trigger servo; they are retained as background sources, not current scope statements.

## 6. Current verdict

**Self-check PASS for the auto-fire CAD/static geometry and hardware-free protocol/state-machine tests only.** Firmware compile/hardware tests, live host tests and all physical trigger/electrical/linkage safety verification remain open and mandatory before powered/live operation. See `docs/AUTOFIRE.md` §8–§9 and `docs/SAFETY.md`.
