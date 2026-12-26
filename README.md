# ORCAS-inspired Camera-Guided Foam-Dart Turret — 12 V Auto-Fire CAD + Control Package

An editable, dimensionally constrained CadQuery mechanical design and control package for a **camera-guided, automatic-firing 12 V foam-dart turret** built around the 26-item component list and inspired by the ORCAS project and `turret-sim`. The laptop runs target detection, PID aiming and fire gating; an ESP32 drives the pan/tilt STS3215 servos, an MG90S-class trigger servo over a 2 mm Bowden cable, and an opto-isolated fire-enable module that interrupts blaster drive power.

The package contains printable STLs, per-part and full-assembly STEP files, parametric CAD source, verification scripts/reports, an ESP32 firmware source, laptop host software/tests, a BOM (the complete 26-item list plus extra auto-fire kit items A1–A7), and printing/assembly/safety/auto-fire documentation.

> **Status:** The **auto-fire upgrade self-check** passes: CAD rebuild and static collision checks are clean for the modeled envelopes, and hardware-free protocol/host state-machine tests pass (see `verification_autofire.md`). **This is not a physical or independent verification of the upgrade:** the ESP32 firmware is source-complete but **not compiled/flashed/bench-tested** here; the OpenCV/pyserial live host path has **not** run; the MG90S geometry/trigger location, Bowden linkage, 5 V BEC, fire-enable load rating and physical E-stop/blaster power interruption are **not verified**. The prior independent audits (`verification_independent_final.md`, `verification_independent_geometry.md`) are historical and cover only the **pre-auto-fire manual-firing** package (commit `3f7cdc5`). Do not load darts or connect blaster power until all hardware gates in `docs/AUTOFIRE.md` §9 and `docs/SAFETY.md` are closed and the staged commissioning passes.

## Headline numbers

| Item | Result |
|---|---|
| Hard envelope limit | ≤ **300 mm high × 250 mm long × 250 mm wide** (H × L × B) |
| Static envelope (tilt 0°) | **200.12 × 222.06 × 294.53 mm** padded OCC (`verification.json`); limiter is camera top Z; margins ≈ 49.9 B / 27.9 L / 5.5 H |
| Tilt sweep envelope (±10°) | **200.12 × 245.31 × 295.64 mm** padded at −10° (hard limit passed; tight length/height margins) |
| Moving-vs-static overlap at −10°/0°/+10° | **0 flagged > 2 mm³**, max overlap 0.00 mm³ |
| Static pairwise check | **31 shapes, 46 bbox-overlap pairs tested, 0 flagged, 0 errors** (`static_collision_report.json`) |
| Base conflict resolution | 32 × 22 cm list base is impossible under the 250 mm limit → **200 × 200 mm rounded-square base (R24)**, split floor/shell/deck |
| Printed parts | **10 unique / 13 instances**; every printed-part STL watertight/winding-consistent and fits a 220 × 220 × 250 mm bed |
| Printed mass (solid-equivalent) | **≈986,434 mm³ ≈ 1.25 kg** at PETG 1.27 g/cm³; cradle print **87.4 × 188.0 × 175.0 mm** (vol 158,292.6 mm³) |
| Auto-fire trigger bracket | Integral to `cradle_frame`: servo axis `(39.5, −51.25)`, shaft tip Z = 174.0, shelf X = 20.4–57.0 / Y = −60..−42.5 / Z = 157–160; body-to-blaster X gap 8.1 mm; shelf-to-tilt-servo 30.13 mm; shelf-to-swept-cheek ref 8.5 mm |
| Auto-fire fire module bay | Base-left floor, generic opto module `36 × 22 × 12 mm` at centre `(−75.5, −50.0)`, Z = 14–26, zip-tie slots `(−85,−65)`/`(−66,−65)` |
| Auto-fire hardware kit | Extra BOM items **A1–A7**: MG90S metal-gear servo, 2 mm Bowden/clevis/return-spring kit, opto fire-enable module (or + DC relay), fused **5 V BEC ≥2 A** for trigger servo, M2 servo hardware, inline XT30 blaster cutoff harness/wire, fuses/pull resistor/flyback diode/connectors |
| Control split | Laptop = HSV detection + PID aiming + lock dwell + `--arm`/cooldown/shot-limit fire gate + heartbeat thread; ESP32 = pan/tilt bus, trigger PWM, fire-enable GPIO, E-stop monitor, watchdog/pulse/dwell/limits |
| Hardware E-stop | Physical NC loop + DC-rated contactor/relay directly removes turret servo bus, MG90S 5 V BEC and blaster supply; GPIO27/GPIO26 are secondary only |

**The ±10° tilt margins are tight by design** (~4.7 mm length, ~4.3 mm height beyond the padded model). Real blaster, camera, rails and cables can consume them. **Never quote “0 overlaps” without the envelope/modeling scope limits** in `docs/DESIGN.md` §5.1 and `verification_autofire.md`.

## What is in this repository

| Path | Contents |
|---|---|
| `cad/params.py` | Single source of truth for all dimensions (mm), including trigger servo/bracket and fire-enable module envelope. Edit here first. |
| `cad/parts_base.py` | Foot, base floor (with fire-module tie slots), base shell, top deck, pan servo bracket, turntable. |
| `cad/parts_motion.py` | Yoke, pivot spacer, cradle frame (with integrated MG90S shelf/web/cutout/ear holes), camera platform. |
| `cad/parts_ref.py` | Non-printed reference envelopes (blaster, webcam, STS3215 servos/horns, bearing, electronics, E-stop, switch, **MG90S trigger servo**, **fire-enable module**). |
| `cad/build.py` | Rebuilds all STL/STEP files, writes `verification.json`; runs envelope/tilt-sweep/moving-vs-static checks including the trigger servo in the tilt group. |
| `cad/check_static.py` | Static pairwise interference check across all printed/reference shapes; writes `static_collision_report.json`. |
| `stl/*.stl` | Current print-oriented STLs for the 10 unique printed parts + `turret_assembly_preview.stl` (all components, not for printing). |
| `step/parts/*.step` | Individual printed parts in world assembly coordinates. |
| `step/orcas_foam_turret_assembly.step` | Full assembly STEP with printed parts + reference envelopes. |
| `verification.json`, `static_collision_report.json` | Current build/geometry/envelope/collision/clearance reports. |
| `verification_autofire.md` | **Current self-check** of auto-fire CAD/static checks + software tests, firmware/live-path status and open hardware gates. |
| `verification_independent_final.md`, `verification_independent_geometry.md` | **Historical pre-auto-fire independent audits** of commit `3f7cdc5` (bannered with scope note; do not treat as auto-fire verification). |
| `firmware/turret_controller/turret_controller.ino` | ESP32 Arduino firmware: ASCII checksummed protocol, STS3215 bus, MG90S PWM, fire-enable/E-stop/watchdog/limits (source-complete, **uncompiled/untested**). |
| `firmware/README.md` | Pinout, wiring assumptions, protocol, state machine, bench test and calibration guide. |
| `software/auto_turret.py` | Laptop host: OpenCV HSV detection, PID aim, aim-box lock, explicit `--arm` fire gate, cooldown/max shots, heartbeat thread, preview/dry-run. |
| `software/turret_protocol.py`, `software/test_protocol.py` | Shared protocol framing/parser + 7 hardware-free unit tests. |
| `software/test_autoturret_logic.py` | 12 hardware-free tests of the host lock/arm/fire/SAFE state machine with fake clock/detector/link. |
| `software/requirements.txt`, `software/README.md` | Host dependencies and usage/options/limitations. |
| `docs/AUTOFIRE.md` | **Auto-fire source of truth:** architecture, CAD placement, Bowden/MG90S fail-safe caveat, power/E-stop/fire-enable wiring, firmware/host behavior, ORCAS gaps, staged commissioning, open gates. |
| `docs/SAFETY.md` | Hazards, hard rules, automatic-firing rules, E-stop/contactor + fire-enable architecture, return-spring caveat, pre-op checklist. |
| `docs/DESIGN.md` | Architecture, coordinate system, stack-ups, auto-fire bracket/fire-module placement, clearances, assumptions and open items. |
| `docs/BOM.md` | Complete 26-item accounting + extra auto-fire kit **A1–A7**, printed parts/masses, fastener schedule, tools. |
| `docs/PRINTING.md` | Materials, orientation, supports (including new trigger shelf), tolerances/coupons, post-processing. |
| `docs/ASSEMBLY.md` | Step-by-step mechanical/electrical/wiring assembly, trigger/Bowden/fire-enable/BEC installation, calibration/commissioning. |
| `research/` | Source-cited component/blaster/bearing research and ORCAS firmware/software/hardware audits (pre-auto-fire background; bannered where they say manual/no trigger). |

## Base-plate conflict — explicit resolution

The list calls for a **“Base plate, about 32 × 22 cm”**, which violates the **250 × 250 mm** length/width limit. The design resolves this by shrinking the footprint to **200 × 200 mm with R24 rounded corners**, split into floor, perimeter shell and top deck so each fits a 220 × 220 bed and the electronics/E-stop/wiring remain accessible. The list's “rubber feet” become four separate printed 10 mm TPU/PLA feet bonded to the base underside (with optional rubber pads).

## Architecture at a glance

- **Base (Z = 0–70):** four 10 mm feet create an under-floor cable gap; 200 × 200 mm base floor with LiPo tray, adapter bosses, ESP32/alarm slots, four Ø2.4 pan-servo access holes, a Ø12 cable grommet hole at `(0, −30)` and **two fire-enable zip-tie slots at `(−85, −65)` and `(−66, −65)`**; perimeter shell with rear E-stop and rocker cut-outs, side vents and USB entry; separate top deck with Ø10 cable hole at `(90, −50)`; 4-inch lazy susan; 176 mm printed turntable with captive M3 hex-nut pockets for the yoke joint.
- **Pan drive:** pan STS3215 on a 4 mm bracket; bottom tabs fixed by **4 × M2×12 from below**; bracket by **4 × M3×10 + washers/nuts**; pan horn with 4 × M3×6 socket-head in deep counterbores; pan soft limit **±120°** due to cable loops (no slip ring in the 26-item list).
- **Tilt yoke/drive:** single-print U-yoke on the turntable with **608ZZ** left pocket and right tilt STS3215; **tilt axis Z = 173 mm**. Right STS3215 drives cradle through the Ø20 boss with **4 × M3×10 ISO 10642 flat-head only** in 90° conical seats. Compact tapered cradle arms open trigger access and permit tilt-servo M2 driver access; **tilt limit ±10°**.
- **Cradle/blaster/camera:** Worker Nightingale 1.0 reference envelope **220(Y) × 165(Z) × 40(X) mm** in a 4 mm-floor trough; left pivot with printed spacer + **M8×30 ISO 10642** + M8 washer + nyloc; two rear masts carry the separate 100 × 100 × 4 mm camera platform at Z = 261.5–265.5, **6 mm above the blaster reference top**; Logitech C920-class webcam reference top at Z = 294.5 level.
- **Auto-fire trigger bracket in `cradle_frame`:** integral right-side riser web + shelf behind the trough carrying the MG90S with output shaft vertical (+Z), body through a `23.2 × 12.8` cutout, ears on the shelf top with 2 × Ø2.4 holes at 27.5 mm pitch; modeled servo axis `(39.5, −51.25)`, shaft tip Z = 174.0. It tilts with the cradle and is included in `build.py`'s moving group. A 2 mm Bowden cable from the horn to the real blaster trigger guard is required but **not modeled** (trigger location only estimated near Y ≈ 0, Z ≈ 183).
- **Fire-enable and trigger power:** generic opto-isolated MOSFET/relay module (36 × 22 × 12 mm envelope) sits at `(−75.5, −50)` in the base left bay, GPIO26 controlled, load contact interrupting **blaster battery/drive power**. The MG90S runs from a separate **fused 5 V BEC ≥ 2 A** (not ESP32 3V3/USB) so firmware can actively drive trigger release in SAFE/FAULT; pressing hardware E-stop/contactor must directly remove turret servo bus, 5 V BEC and blaster supply.
- **Control:** laptop captures USB webcam, finds the largest target-colour contour, PID-aims pan/tilt, requires continuous target-in-aim-box dwell, explicit `--arm`, fresh telemetry and no E-stop/fault, then sends `ARM`/`FIRE,ms`; a heartbeat thread stops `HB` if the vision loop stalls (ESP32 300 ms watchdog releases trigger + fire-enable). The ESP32 enforces boot-SAFE, pulse 60–350 ms, 250 ms release dwell, soft limits ±120°/±10°, slew 60°/20° per s, E-stop FAULT latch and rejects `MOVE` in FAULT.

Auto-fire architecture and staged commissioning are detailed in **`docs/AUTOFIRE.md`**; firmware/software details are in `firmware/README.md` and `software/README.md`.

## Rebuild, tests and flash

CAD requirements: Python 3.10+, CadQuery 2.8+, trimesh, numpy (Pillow for research only). From the project root:

```bash
python3 cad/build.py            # ~20–35 s here; regenerates STL/STEP + verification.json
python3 cad/check_static.py     # ~10–20 s; writes static_collision_report.json
```

`cad/build.py` exits successfully only if every printed part is a valid BREP, every printed STL is watertight/winding-consistent, all parts fit the 220 × 220 × 250 mm bed, hard envelope passes at level and tilt endpoints, and no moving-vs-static overlap exceeds 2 mm³. Tilt is sampled at −10°/0°/+10°; pan rotation and dense sampled tilt were only in the historical independent pre-auto-fire audit. To adapt dimensions, edit `cad/params.py` and rebuild both scripts.

Hardware-free software tests (standard library only; no OpenCV/pyserial needed):

```bash
python3 software/test_protocol.py         # 7 tests
python3 software/test_autoturret_logic.py # 12 tests (fake clock/detector/link)
python3 -m py_compile software/auto_turret.py software/turret_protocol.py software/test_protocol.py software/test_autoturret_logic.py
```

Live host requirements and usage are in `software/README.md` (`python3 -m pip install -r software/requirements.txt`). Firmware build/flash/bench steps are in `firmware/README.md`: ESP32 core + ESP32Servo, compile `firmware/turret_controller/turret_controller.ino` and flash — **not done in this environment**. Start with trigger linkage disconnected, blaster unpowered, darts removed.

## Verification before printing or powered/live use

Do **not** print final structural parts or apply power until these are measured/checked against `cad/params.py` and closed on real hardware (summary; full list in `docs/DESIGN.md` §7.2, `docs/AUTOFIRE.md` §9 and `verification_autofire.md`):

1. **Blaster and trigger:** measure Worker Nightingale 1.0 with magazine/rails/grip; confirm envelope, top-rail/height margins, trigger/guard location and force/travel; confirm Bowden anchor/clevis/routing clear over full tilt ±10° and pan ±120°; verify trigger returns when servo power is removed (add a return spring or spring-return solenoid if it sticks).
2. **MG90S and bracket:** caliper-verify body (assumed 22.8 × 12.4 × 28.5 mm), ear span/thickness/hole pitch (assumed 32.1 × 12.4 × 2.5, 27.5 pitch), shaft/horn/wire exit and stall current; test cutout `23.2 × 12.8` and Ø2.4 ear holes on a coupon; confirm horn/Bowden/spring clearances.
3. **Servos/adapter/level shifting:** verify STS3215 tab planes, horn holes, plug depth, IDs/baud/limits; select an adapter/level shifter compatible with 3.3 V ESP32 logic and ≥12.6 V battery (FE-URT-2 TTL side is only 4.8–12 V and is not compliant on a charged 3S pack without verified regulation).
4. **E-stop/fire-enable/fuses/BEC:** verify DC-rated contactor/relay directly removes **both turret servo bus + 5 V BEC and blaster supply** (including separate blaster pack positive), does not auto-restart, and meets DC current ratings; verify fire-enable load contact rating for the real blaster and that GPIO26/load is OFF at boot/SAFE/FAULT; measure actual currents with 2 × STS3215 + MG90S + blaster and size fuses/wires; verify the fused 5 V BEC (≥2 A) voltage/thermal/mounting; verify 5 V is not drawn from ESP32 3V3/USB.
5. **Lazy susan/608ZZ/inserts/print fits:** verify OD/ID/thickness/hole pattern/screw heads; print coupons for Ø22.3 bearing pocket, M3 inserts, Ø2.4/Ø3.4 holes, 40.8 mm trough, camera 1/4"-20 mount and thin webs.
6. **Camera/cables:** verify C920-class body/socket/clip/cable exit; route 30–50 cm tilt-servo extension, trigger servo lead and webcam USB through service loops; verify no snag through full hand sweep; check 7.4 mm pan-plug gap.
7. **Firmware/host:** compile/flash and run `docs/AUTOFIRE.md` Stage 1–3 bench tests (GPIO26 fire-enable load test, E-stop FAULT, heartbeat loss, pulse/dwell, MOVE-in-FAULT rejection, host `--dry-run`/no-`--arm`/with-`--arm` logic, camera/Hz on target laptop) before Stage 4 live firing.
8. **Mounting/unmodeled items:** add insulated standoffs for ESP32, retention for BEC/relay/fuse holder/LiPo, strain relief/grommets, and verify the unmodeled fire-enable/BEC/relay/wiring fit inside the base.

## Important caveats (read before building or operating)

- **Automatic firing changes the risk profile.** A software-armed trigger can fire without a human pulling it. Read `docs/SAFETY.md` and `docs/AUTOFIRE.md`; the hardware E-stop/contactor, blaster power interruption and trigger-return verification are mandatory, not optional. Do not operate until the staged commissioning in `docs/AUTOFIRE.md` §8 passes with the blaster unpowered and darts removed first.
- **MG90S is not fail-safe unpowered.** Gear friction can hold a pulled trigger if 5 V is lost. Firmware keeps the servo powered to drive release in SAFE/FAULT, and fire-enable/E-stop remove blaster power, but you must verify trigger return with power removed and add a light return spring/spring-return solenoid if needed.
- **Tight envelope/clearance margins:** ±10° tilt length/height margins are only ~4.7/4.3 mm; blaster-to-trough side clearance 0.4 mm; tilt horn/boss radial clearance ~0.50–0.53 mm; near M2 counterbore web 0.69 mm; trigger body-to-blaster gap 8.1 mm; trigger shelf-to-cheek reference 8.5 mm. Print coupons, check for elephant-foot/over-extrusion and re-run CAD checks after any measurement change.
- **Independent audits are pre-auto-fire.** See the scope banners in `verification_independent_final.md` and `verification_independent_geometry.md`; the current auto-fire self-check is `verification_autofire.md`.
- **Unmodeled auto-fire parts:** Bowden cable, clevis, full horn sweep, M2 screws, 5 V BEC, relay/contactor, fire-enable leads, trigger servo cable and service loops are not in the interference checks. The fire-enable envelope is generic; the real module/relay must be measured and fitted.
- **Serial-bus adapter voltage:** FE-URT-2 representative TTL side is specified 4.8–12 V, below a charged 3S pack (12.6 V). Buy an adapter explicitly rated ≥12.6 V or use an ESP32 3.3 V↔TTL half-duplex level shifter with common ground; see `firmware/README.md`.
- **E-stop/fuse ratings:** the modeled Schneider XB5AS8442 NC contact block is not rated to break servo/blaster stall current; use its NC loop to pilot a DC-rated contactor/relay that removes turret servo bus, 5 V BEC and blaster power. “Start with 5 A” may nuisance-trip when the auto-fire loads are added — measure and size fuses/branches; never bypass.
- **Cable service loops:** pan ±120°/tilt ±10° require long flexible servo leads (stock tilt pigtail ~15 cm is short), long USB cable and a trigger-servo lead dressed down from the right cradle to the base; verify full sweep by hand.

## Safety in one paragraph

This device combines a 3S LiPo, motor-driven pan/tilt, an automatic trigger actuator and a foam-dart blaster that can cause eye injury. Treat it as a real projectile device: always wear impact-rated eye protection, keep the muzzle pointed at a safe target/backstop, keep people and animals out of the line of fire, unload darts and disconnect power when adjusting or storing, and charge LiPo packs only outside the turret on a non-flammable surface using a balance charger and fire-resistant bag. Verify the hardware E-stop/contactor removes all motive/blaster power and use the fuse/cutoff/fire-enable layers in `docs/SAFETY.md`. Never leave the turret armed, loaded or powered unattended. Local law and a site-specific safety assessment apply; this package is not certified or legally compliant for any particular use.

## License / provenance

Original CAD, documentation, firmware and software in this repository were created for this project from the 26-item list, the public ORCAS audits in `research/`, and public component research. Purchased component dimensions and vendors remain subject to their own datasheets and your physical verification. ORCAS concepts were used only as inspiration; no ORCAS code is copied.
