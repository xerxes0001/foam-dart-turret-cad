# ORCAS-inspired Camera-Guided Foam-Dart Turret — 12 V CAD Package

An editable, dimensionally constrained CadQuery mechanical design for a **camera-guided 12 V foam-dart turret** built from the 26-item component list, inspired by the ORCAS project and `turret-sim`. The package contains printable STLs, per-part and full-assembly STEP files, a parametric Python CAD source, verification scripts/reports, a BOM, and printing/assembly/safety documentation.

> **Status:** Geometry source, generated artifacts, and all docs are complete for the reference envelopes used. Final independent re-audit (`verification_independent_final.md`) verdict: **CONDITIONAL PASS** as a CAD+docs package — all first-audit geometry blockers are repaired and probe-clean, but **powered operation remains gated on physical-hardware measurements** (see [Verification before printing](#verification-before-printing)). This is a manual-firing mounting/cradle design; it contains **no firing mechanism or trigger actuator**.

## Headline numbers

| Item | Result |
|---|---|
| Hard envelope limit | ≤ **300 mm high × 250 mm long × 250 mm wide** (H × L × B) |
| Static envelope (tilt 0°) | **200.1 × 222.1 × 294.5 mm** padded OCC (`verification.json`); 200 × 222 × 294.5 exact |
| Tilt sweep envelope (±10°) | **200.1 × 245.3 × 295.6 mm** padded; dense max ≈295.68 mm near −8° |
| Margins at ±10° tilt | **~49.9 mm width, ~4.7 mm length, ~4.3 mm height** |
| Combined pan ±120° + tilt ±10° | Worst extent ≈**248.5 mm** (≈1.5 mm margin), max plan radius **124.27 mm** (0.73 mm radial margin); independent dense audit, not stored by `build.py` |
| Base conflict resolution | 32 × 22 cm list base is impossible under the 250 mm limit → **200 × 200 mm rounded-square base (R24)** |
| Printed parts | **10 unique / 13 instances**; every STL watertight and fits a 220 × 220 × 250 mm bed |
| Interference checks | Moving-vs-static at −10°, 0°, +10°: **0 flagged overlaps > 2 mm³**; static pairwise across 29 printed/reference shapes: **0 flagged, 0 errors**; final independent re-audit (dense tilt, pan spots, combined) confirms 0 flagged >2 mm³ and **CONDITIONAL PASS** (hardware gate open) |

**The height and length margins at ±10° are tight by design.** Real blaster, webcam and horn tolerances can consume them. Verify the physical parts against `docs/DESIGN.md` before committing filament/time.

## What is in this repository

| Path | Contents |
|---|---|
| `cad/params.py` | Single source of truth for all dimensions (mm). Edit here first. |
| `cad/parts_base.py` | Foot, base floor, base shell, top deck, pan servo bracket, turntable. |
| `cad/parts_motion.py` | Yoke, pivot spacer, cradle/camera mast frame, camera platform. |
| `cad/parts_ref.py` | Non-printed reference envelopes (blaster, webcam, servos, horns, bearings, electronics, E-stop, switch). |
| `cad/build.py` | Rebuilds all STL/STEP files and writes `verification.json`; runs envelope + moving/static checks. |
| `cad/check_static.py` | Independent static pairwise interference check across all printed and reference shapes; writes `static_collision_report.json`. |
| `stl/*.stl` | Current print-oriented STLs for the 10 unique printed parts + `turret_assembly_preview.stl` (all components, not for printing). |
| `step/parts/*.step` | Individual printed parts in world assembly coordinates. |
| `step/orcas_foam_turret_assembly.step` | Full-assembly STEP with printed parts + reference envelopes. |
| `verification.json` | Build, envelope, collision, and clearance report. |
| `static_collision_report.json` | Static pairwise interference report. |
| `verification_independent_geometry.md` | First independent geometry audit (pre-repair conditional/fail findings; retained as historical record). |
| `verification_independent_final.md` | Final independent re-audit of repaired geometry and docs: **CONDITIONAL PASS**, all S1 geometry blockers fixed; hardware measurements remain open. |
| `docs/DESIGN.md` | Architecture, coordinate system, stack-ups, clearances, assumptions and limitations. |
| `docs/BOM.md` | **All 26 list items accounted for**, plus printed parts, fasteners, filament, tools. |
| `docs/PRINTING.md` | Material, orientation, supports, tolerances, coupon tests, post-processing. |
| `docs/ASSEMBLY.md` | Step-by-step mechanical/electrical assembly, torque/thread notes, cable routing. |
| `docs/SAFETY.md` | LiPo, E-stop/fuse/cutoff safety chain, mechanical safety, PPE, operating limits. |
| `research/` | Source-cited component dimension research, blaster/bearing/print research, and full ORCAS firmware/software/hardware audits. |

## Base-plate conflict — explicit resolution

The list calls for a **“Base plate, about 32 × 22 cm”**. That cannot fit the required **250 mm length × 250 mm width** envelope. The design resolves this explicitly by shrinking the footprint to **200 × 200 mm with 24 mm corner radii**, still large enough to carry the 4-inch lazy susan, pan servo, electronics, 3S LiPo and 10 mm under-floor cable-routing feet. It prints on a 220 × 220 mm bed and is split into separate floor, shell and top deck for clean printing and electronics access. The list's “rubber feet” become four separate printed 10 mm feet (TPU recommended), bonded to the base underside, with optional adhesive rubber pads.

## Architecture at a glance

- **Base (z=0–70):** four 10 mm feet; 200 × 200 mm base floor with battery tray (XT60 exit notches), adapter bosses, strap/tie slots, four Ø2.4 pan-M2 access holes and a **Ø12 pan-cable grommet hole at (0, −30)**; perimeter shell with rear E-stop and rocker-switch cut-outs, side vents, USB entry; separate top deck with moved **Ø10 cable hole at (90, −50)**; 4-inch lazy-susan bearing; 176 mm printed turntable on a Ø44 hub coupled to the pan servo horn. Turntable underside carries four **captive M3 hex-nut pockets** for the yoke joint.
- **Pan drive:** pan STS3215 on a 4 mm bracket on the base floor, bottom-tab plane z=18 mm. Connector plugs hang through the bracket/floor window into the **10 mm under-floor gap** (7.4 mm usable below plugs). Pan servo bottom tabs are fixed by **4 × M2×12 inserted from below through new floor access holes**; bracket by **4 × M3×10 + washers/nuts**. Pan horn top z=52.6 mm; **4 × M3×6 socket-head** in deep counterbores give 4.0 mm clamp + 2.0 mm thread into the horn. Pan centre-screw recess is **Ø9 × 2.5 deep** (1.0 mm clearance).
- **Tilt yoke:** single-print U-yoke on turntable (base z=70–76 mm), fixed by **4 × M3×12** through yoke/turntable into captive hex nuts at `(-33.5, ±47.5)` and `(27.5, ±47.5)` (bearing OD cleared ≥0.59 mm). Left cheek press-fits **608ZZ** in a Ø22.3 pocket; right cheek has a Ø21 hole and four Ø2.4 M2 clearance holes (Ø4 × 2 counterbores) into the tilt servo top tabs. **Tilt axis is at Z = 173 mm.**
- **Tilt drive:** right STS3215 (top-tab plane x=31.4 mm, axis x=47.3 mm) drives the cradle through an integral Ø20 boss in the right arm (0.50 mm radial clearance in Ø21 hole). **4 × M3×10 ISO 10642 flat-head screws only** in 90° conical seats per PCD14 diagonal tie boss to horn (~1.65–1.8 mm thread engagement; socket-head screws cannot seat in the 90° cone, sit ~2.7 mm proud into the tray/blaster space and change clamp/engagement). Compact tapered cradle arms (wall top z=129 to arm top z=196, half-width 28→14) leave the far M2 pair clear and use Ø4.2 relief holes for the near pair. Tilt M2 access is available only with the blaster removed (best: install M2 before cradle); near-pair relief holes require a driver/bit ≤Ø4.2.
- **Cradle / pivot:** 220 × 165 × 40 mm Worker Nightingale 1.0 reference blaster in a 4 mm-floor trough (side walls to z=129, 0.4 mm/side nominal clearance) with retaining-strap slots; left pivot uses the 608ZZ + **printed spacer OD12 × 4.0** (inner race only) + **ISO 10642 M8×30 countersunk flat-head** in a 90° conical seat in the thickened 5.6 mm left arm + M8 washer + nyloc nut. Two rear masts carry a **separate 100 × 100 × 4 mm camera platform** at **z=261.5–265.5**, giving a **6.0 mm gap above the blaster top (255.5)**; four M3×8 screws into inserts and a central Ø6.6 / Ø12.4×1.6 counterbored 1/4"-20 camera hole.
- **Camera:** Logitech C920-class 1080p webcam body (94 × 24 × 29 mm) centered at (0, −5), lens toward +Y; bottom at z=265.5, **top at z=294.5 mm level**.
- **Motion limits:** tilt **±10°**; pan soft limit **±120°** because no slip ring is in the list. Firing is **manual**; no trigger servo or firing actuator.

## Rebuild from source

Requirements: Python 3.10+, CadQuery 2.8+, trimesh, Pillow (for research only). From the project root:

```bash
python3 cad/build.py          # ~19 s on the development phone; writes STL/STEP + verification.json
python3 cad/check_static.py   # ~10–20 s; writes static_collision_report.json
```

`cad/build.py` exits successfully only if every printed part is a valid BREP, every STL is watertight, all parts fit the 220 × 220 × 250 mm bed, and envelope/moving-static checks pass. To adapt dimensions, edit `cad/params.py` (all values in mm) and rebuild. `verification.json` samples tilt only at −10/0/+10° and does not pan; the independent dense/combined checks are reported in docs and the audit file.

## Verification before printing

Do **not** print final structural parts until these are measured with calipers and checked against `cad/params.py`:

1. **Blaster:** overall length × height × width with magazine/rails fitted (reference assumes 220 × 165 × 40 mm); tilt-pivot CG offset; trigger and magazine clearance from the trough walls and compact arms; top-rail height vs the 6 mm platform gap; manual firing access. Margins are only ~4.7 mm length and ~4.3 mm height at ±10° tilt, and **~1.5 mm combined pan+tilt length / 0.73 mm max-radius**.
2. **Webcam:** exact body envelope and cable exit; whether it has a real 1/4"-20 thread or only a clip; lens height; trim/replace the mount if needed.
3. **STS3215 servos and supplied horns:** verify tab plane spacing (31.8 mm), horn face/height, horn hole pattern (CAD assumes four M3 holes on PCD14 at 45° diagonals ±4.95 mm), connector/plug depth, and top/bottom M2 pilot-hole positions/depth.
4. **Lazy susan bearing:** OD, thickness, centre bore and hole pattern; match the printed radial slots or adjust `TURN_SLOT_*`/`params.py`.
5. **3S LiPo and electronics:** pack dimensions vs the 108 × 36 mm tray; adapter mounting pattern and **voltage rating ≥12.6 V** (see caveat below); E-stop contact DC rating; rocker switch depth/rating.
6. **Print fit coupons:** 608ZZ pocket Ø22.3, M3 heat-set inserts, M2/M3 clearance holes, 1/4"-20 screw/camera interface, trough width 40.8 mm, thin 0.69–0.8 mm webs and lazy-susan head clearance.

Key unresolved/open hardware items are tracked in [docs/DESIGN.md](docs/DESIGN.md#verification-caveats-and-open-items) and [docs/BOM.md](docs/BOM.md).

## Important caveats (read before building)

- **Serial-bus adapter voltage:** the researched FE-URT-2 representative has a TTL side specified 4.8–12 V, below a fully charged 3S LiPo (12.6 V). Buy an adapter explicitly rated ≥12.6 V, or use FE-URT-2 only for bench configuration and drive the STS3215 bus directly from the ESP32 with a level shifter/common ground. The CAD envelope assumes FE-URT-2 dimensions.
- **E-stop DC rating:** the modeled Schneider XB5AS8442 NC contact is not rated to break 12.6 V motor/servo stall current directly. Use its NC contact only to pilot a properly rated contactor/relay or add a DC-rated switching device that removes battery power; verify the exact contact block rating. See `docs/SAFETY.md`.
- **Fuse sizing:** “start with 5 A” may nuisance-trip if two servos stall and the blaster motor is supplied through the same fuse. Measure actual current and size the main fuse/circuit protection conservatively; never bypass the fuse.
- **Blaster firing is manual:** no trigger servo, linkage or electronic firing control exists in this CAD. The trough walls may need trimming/cut-outs after fitting the real blaster so the trigger and magazine remain accessible.
- **Cable service loops:** pan travel is limited to ±120° and tilt to ±10°. The stock 15 cm tilt-servo pigtail is likely too short to reach the base electronics — plan an extension/splice and strain-relieved service loops through the top-deck cable hole. Cables are not included in collision sweeps.
- **Tight clearances:** tilt horn/boss radial clearance to the Ø21 cheek hole is ~0.50–0.53 mm; near M2 counterbores leave ~0.69 mm webs; blaster-to-trough side clearance is 0.4 mm; floor well leaves only 0.3 mm to the pan connector plug at x-min; combined pan+tilt margin is ~1.5 mm length / 0.73 mm radius. Print fit coupons and check for elephant-foot/over-extrusion before forcing parts. Verify the actual M8 countersunk head: a typical ISO 10642 head (dk16, k≈4.4) seats ≈0.38 mm proud of the inner arm face, leaving ≈0.02 mm nominal to the blaster envelope at X = −20.
- **Pivot hardware:** M8×30 ISO 10642 countersunk flat-head in the left arm conical seat, printed spacer OD12 × 4.0 (inner race only), M8 washer + nyloc nut outboard. Verify actual head angle/height and bearing inner race contact.
- **Feet/retention:** feet are modeled as plain printed pads under the base; bond them with VHB/epoxy or add rubber pads, and use **M3×8 button-head** corner screws (recessed 2.2 mm counterbores) so heads do not protrude into the feet.
- **No slip ring, no trigger actuator, no automated targeting electronics/firmware:** this package is mechanical CAD + BOM + documentation; it does not implement vision/PID software.

## Safety in one paragraph

LiPo batteries can ignite if shorted, crushed, over-discharged or charged unattended. Charge only outside the turret, on a non-flammable surface, using a balance charger, in a fire-resistant bag, and never leave it unattended. Use the fuse, manual cutoff switch and E-stop safety chain described in `docs/SAFETY.md`; keep the E-stop reachable, verify it removes power, and wear eye protection for everyone nearby. Treat the blaster as a real projectile device even though the turret only provides manual aiming/mounting; never aim at people or animals.

## License / provenance

Original CAD, documentation and verification scripts in this repository were created for this project from the 26-item list, the public ORCAS repository audits in `research/`, and public component research. Purchased component dimensions and vendors remain subject to their own datasheets and your physical verification.
