# Independent Geometry Audit — ORCAS Foam-Dart Turret CAD

> **Historical scope note (added for the auto-fire upgrade):** This independent geometry audit covers the **pre-auto-fire manual-firing CAD package** (commit `3f7cdc5`). Its findings and shape counts are retained as a historical record but do **not** cover the auto-fire trigger bracket, MG90S envelope, fire-enable module, firmware or software; see `verification_autofire.md` and `docs/AUTOFIRE.md` for the current scope and open gates.

**Auditor role:** independent verifier (different model from implementer), evidence-driven.
**Scope audited:** `cad/params.py`, `cad/parts_base.py`, `cad/parts_motion.py`, `cad/parts_ref.py`,
`cad/build.py`, `cad/check_static.py`, `cad/util.py`; generated `stl/`, `step/`,
`verification.json`, `static_collision_report.json`; context in `research/`.
`docs/` is empty at audit time.
**Hard envelope:** ≤ 300 (H) × 250 (L, Y) × 250 (B, X) mm.
**Method:** source read in full; arithmetic recomputed from `params.py`; reruns executed in a
scratch copy (`/tmp/opencode/audit/copy`) so the audited tree was not modified; original
SHA-256 hashes re-checked at the end (unchanged). Independent checks used CadQuery/OCC
(import, intersect, dense rotation) and trimesh on the original STLs. No files in
`cad/`, `stl/`, `step/`, `verification.json` or `research/` were modified.

## Summary verdicts

| # | Item | Verdict |
|---|------|---------|
| 1 | Parametric consistency; generated files reflect source | **PASS** |
| 2 | Geometry / envelope / watertight / STEP | **CONDITIONAL PASS** (modeled boxes pass; combined pan+tilt margin ≈1.5 mm; preview STL not printable) |
| 3 | Fit / clearance arithmetic | **CONDITIONAL** (most arithmetic correct; yoke-to-turntable joint **FAIL** as modeled; several sub-mm webs/marginal engagements) |
| 4 | Hardware / design realism / assembly access | **FAIL as documented** (no docs; pan-M2 and tilt-M2 access conflicts, trigger access unverified & geometrically enclosed, lazy-susan pattern unmeasured, camera underside hardware has no space, cable loops unmodeled) |
| 5 | `verification.json` / `static_collision_report.json` claims; missing docs | **CONDITIONAL** (claims reproduced exactly *for the modeled envelopes at sampled angles*; they do not support real-part assembly. Docs/BOM/printing/assembly/safety still to be written — required contents in §5.3) |

**Overall: CONDITIONAL — do not build the assembly until the S1 repairs in §6 are resolved.**
The ten printed solids themselves are valid, watertight and envelope-compliant at home
position; the blockers are joints/access/real-part interfaces that the envelope models
either omit or contradict.

---

## 1. Parametric consistency and reproducibility — PASS

Rerun in scratch copy (originals untouched):

- `python3 cad/build.py` — exit 0, wall 33.6 s (script-internal `build_seconds` 18.7 s vs
  18.4 s stored; this is the only `verification.json` difference — JSON is otherwise
  **identical**, verified by parsed comparison).
- `python3 cad/check_static.py` — exit 0, 25.8 s, output byte-identical to the stored
  `static_collision_report.json` (29 shapes, 40 bbox-overlap pairs checked, 0 flagged).
- All 11 STLs (10 parts + preview) are **byte-identical** (SHA-256) after rerun.
- All 10 per-part STEPs are identical except the `FILE_NAME` timestamp line; identical
  byte size. The assembly STEP is identical in size (2,010,776 B) and geometry
  (independent import, both trees: valid, volume 2,872,506.1 mm³, 31 solids,
  bbox X −100…100, Y −112…110, Z 0…295.5); the 468 diff lines are only timestamp plus
  colour/presentation entity ordering at the file tail.
- Source→parts mapping checked: 10 printed builders in `build.py:98-109` = 10 STLs +
  10 per-part STEPs; 13 printed instances = 4 feet + 9 singles. Dimensions in
  `params.py` are actually consumed by `parts_base.py`/`parts_motion.py`/`parts_ref.py`
  (spot-traced for every number used in §3); no orphan overrides found. The only
  hard-coded geometry outside `params.py` is in the part functions themselves
  (windows, slots, counterbores — audited in §3/§4).

Caveat: reproducibility proves *deterministic regeneration*, not correctness of the
dimensions against physical parts (see §4/§5).

## 2. Geometry, envelope, meshes, STEP — CONDITIONAL PASS

### 2.1 Static envelope (independent OCC import of original assembly STEP)

Exact (CadQuery `BoundingBox` on the imported assembly, no padding):
**200.00 (X) × 222.00 (Y) × 295.50 (Z) mm**, bbox X −100…100, Y −112…110, Z 0…295.5.
Margins: X 50.0, Y 28.0, Z 4.5 mm. Drivers: Y-min = e-stop head (−112);
Y-max = blaster envelope (+110); Z-max = webcam top (266.5+29 = 295.5).
`verification.json` reports 200.12 × 222.06 × 295.53 — the +0.06/side is OCC
bounding-box tolerance padding on the generated shapes, not real geometry. **PASS.**

### 2.2 Tilt sweep (my dense re-computation, every 2°, OCC bboxes of moving group)

Moving group as in `build.py` (cradle, camera platform, blaster, webcam, tilt horn)
rotated about the tilt axis (Y=0, Z=180):

| Tilt | Y extent | Z-max |
|------|----------|-------|
| −10° | 245.31 | 296.70 |
| −8° | 240.82 | **296.74** |
| 0° | 222.00 | 295.50 |
| +8° | 240.82 | 295.35 |
| +10° | 245.31 | 294.96 |

Dense sweep union: **200.00 × 245.31 × 296.74**, margins **Y 4.69 mm, Z 3.26 mm**.
`build.py` samples only −10/0/+10°; the true Z-max occurs at −8° (296.74 vs
endpoint-sampled 296.70) — a 0.04 mm underestimate, immaterial here but proof that
endpoint-only sampling is not a bound in general. **PASS for modeled boxes.**

### 2.3 Combined pan + tilt (not checked by `build.py`; my analytic/OCC check)

`build.py` never rotates the pan axis. Tessellated-vertex + analytic rectangle
calculation over pan −120…+120° at tilt ±10°:

- Worst axis-aligned extent = **248.53 mm** (the diagonal of the tilted blaster plan
  rectangle 40 × 245.31, attained at pan ≈ ±81°), margin **1.47 mm** to 250.
- Max plan radius of any tilted moving vertex = **124.27 mm** (blaster corner
  (±20, ±122.65)), margin **0.73 mm** to the Ø250 swept-footprint radius of 125 mm
  used in `research/blaster_bearing_hardware.md`.
- At pan ±120° / tilt ±10° specifically: X 232.4 × Y 212.0 — comfortable.

**CONDITIONAL:** combined-motion compliance holds for the *modeled boxes* by
≈1.5 mm. There is no allowance left for real protrusions beyond those boxes
(blaster rails/magazine/trigger protrusions, webcam lens hood/clip, cable loops,
screw heads) at the tilted corners. Any such protrusion >1.5 mm at a blaster
corner breaks the 250 mm / Ø250 criterion at some pan/tilt combination.

### 2.4 Collisions

- My OCC re-run of moving-vs-static at tilt −10/−5/0/+5/+10°: **0 overlaps >2 mm³**
  (matches `build.py` endpoint claim, extended to intermediates).
- Pan rotation spot-checks (correct grouping: turntable/yoke/tilt-servo/cradle group
  vs static base group; a first pass with the 608/pivot bolt wrongly held static
  produced artifacts and was discarded): pan −120/−90/0/+90/+120° at tilt 0 and
  combined (tilt ±10°, pan ±90/±120°): **0 overlaps >2 mm³**.
- `check_static.py` reproduced: 29 shapes, 40 pairs, 0 flagged >2 mm³ at tilt 0.
  Scope limits in §5.2.
- No minimum-distance claims are made: CadQuery version here lacks `distToShape`;
  clearances below are analytic, not OCC distance queries.

### 2.5 Meshes and STEP

Independent trimesh on originals: all 10 printed STLs **watertight, consistent
winding, positive volume, single body**, face counts and volumes match
`verification.json` to ≤0.05 mm³ / 0 faces. Per-part STEPs import as **valid single
solids** with volumes identical to the B-rep values in `verification.json`
(e.g. base_bottom_plate 168,532.0 mm³, 200×200×18 at Z 10…28 in assembly frame).
Assembly STEP: valid, **31 solids** = 29 shapes + 1 extra each from `REF_estop`
(body+head, separated by the 4 mm wall — collar not modeled) and `REF_rocker`
(body+bezel, separated by the panel pocket); harmless but should be noted in docs.

**Not watertight:** `stl/turret_assembly_preview.stl` (199 bodies, `is_watertight=False`)
— it is a compound preview of overlapping parts. It must not be presented as printable.
`verification.json` correctly does not claim it watertight; the docs must say so.

Print-bed claim (`fits_220x220x250_bed`): recomputed dims are ≤200.1×200.1×18
(base plates), turntable 176.1×176.2×17.5, cradle 60.8×188×169, yoke
69.4×104×156 — all pass even on a 210×210 usable bed. **PASS.**

## 3. Fit / clearance arithmetic — CONDITIONAL (one FAIL sub-item)

All values recomputed from `params.py`. "OK" = arithmetic verified and ≥~1 mm nominal
clearance where it matters; "Marginal" = correct arithmetic, <1 mm or <1×diameter
engagement; "FAIL" = cannot assemble as modeled.

### 3.1 Pan stack — mostly OK, two marginals

| Check | Value | Verdict |
|---|---|---|
| Servo case top (48.3) to deck underside (52) | 3.7 mm | OK |
| Horn top (52.6) to deck underside (52) | −0.6 (horn top is 0.6 *above* deck underside plane, inside the Ø56 deck hole) | OK (inside hole, radial clearance 18.0) |
| Hub Ø44 radial clearance to bearing ID Ø56.7 / deck hole Ø56 | 6.35 / 6.0 mm | OK |
| Horn Ø19.95 radial clearance to bearing ID | 18.38 mm | OK |
| Turntable disc underside (64) to bearing top (63.94) | **0.06 mm** | Marginal — any FDM warp/print error makes the disc scrape the bearing top ring (acceptable only if that ring is screwed to the disc; see §4.3). Disc-to-deck gap is 8.0 via the bearing. |
| Pan horn centre-screw top (54.1) to hub recess ceiling (52.6+1.7=54.3) | **0.2 mm** | Marginal — increase recess depth. |
| Idler boss bottom (15.6) passes through the bracket window (bracket 14…18, tab plane 18) | Boss protrudes 2.4 below the tab plane into the through-window; 1.6 mm of boss remains inside the bracket thickness | OK geometrically |
| Plugs (bottom 7.4) vs table (Z=0) / floor underside (10) | 7.4 above table; 2.6 below floor underside, through floor well (x 10.3…30.2, y ±10.3) | Arithmetic OK; **cable bend FAIL** — see §4.4 |
| Plug margins in bracket window (x 10.5…30, y ±10) | x-min 0.5, y 0.8 mm; **connector bay (x …29.9) margin to window end (30) = 0.1 mm** | Marginal — FDM tolerance will scrape the bay housing. |
| M3×6 socket into pan horn: counterbore seat 56.6, clamp to horn top 52.6 = 4.0, engagement 6−4 = **2.0 mm** (0.67×Ø), tip at 50.6, horn bottom 49.8 (0.8 spare) | Correct as claimed in `verification.json:419` | Marginal engagement; longer screw is impossible (M3×7 tip 49.6 would pass the 2.8 horn into the servo face). 2.0 mm in a POM horn is the design ceiling — thread-locking/assembly torque must be specified. |
| Web, hub horn-hole rim to centre recess: 7.0 − 4.5 − 1.7 | **0.8 mm** | Marginal (thin printed wall at hub bottom). Counterbore-to-counterbore web 3.7 OK. |
| Pan bracket M2 holes (8.3/32.75, ±10.25) to windows | ~1.1–1.65 mm webs | Marginal but printable |

### 3.2 Tilt stack — correct clearances, weak webs and engagements

| Check | Value | Verdict |
|---|---|---|
| Horn Ø19.95 in cheek hole Ø21 radial | 0.525 mm | OK nominal; FDM hole shrink + horn mould tolerance eats this — coupon required |
| Cradle boss Ø20 in cheek hole Ø21 radial | 0.50 mm | As above |
| Centre screw (Ø5.5, protrudes 1.5 to x=27.1) in cradle centre hole Ø6.5 | 0.5 radial, 1.5 axial engagement into hole | OK |
| Boss face (28.6) to horn face (28.6) | 0.0 contact | OK (intended face contact) |
| Cradle arm outer (23.9) to cheek inner (25.4) | 1.5 mm axial gap | OK as clearance; **blocks screw access** (§4.2) |
| Tilt horn M3×10 **countersunk**: flat counterbore Ø6×1.5 seat at x=21.9, clamp to horn face 6.7, shank 10−1.65(head)=8.35 → engagement **1.65 mm**, tip 30.25, 1.15 clear of horn back/tab plane 31.4 | Matches the ~1.65 mm expectation **only** for an ISO 10642-type flat head (Ø6 head). A socket-head M3×10 (length excl. head) seats at 21.9 → tip 31.9 = **0.5 mm into the servo tab plane — collision**. Also a flat-bottom Ø6×1.5 counterbore is the wrong seat shape for a conical flat head (point/edge seating, depth scatter). | **Marginal + hardware must be specified exactly**; 1.65 mm = 0.55×Ø into a 2.8 mm horn. |
| Web, nearest M2 pair to Ø21 hole: centre dist √(10.25²+8.3²)=13.19; −10.5−1.1 (Ø2.2 hole) = **1.59 mm**; −10.5−2.0 (Ø4 counterbore) = **0.69 mm** | **Marginal/FAIL-adjacent** — 0.69 mm ligament between counterbore and central hole at the inner face, in the load path of the servo mount. Far pair web 18–19 mm OK. | Redesign advised (§6) |
| Cradle horn holes: thru-hole web to boss OD 10−7.0−1.7 = 1.3 mm; counterbore (Ø6) web to centre hole Ø6.5: 7.0−3.0−3.25 = **0.75 mm** | Marginal thin walls at the boss root | — |
| Tilt clearance: cradle floor bottom rear corner at +10° is at (y−71.6, z79.5); vs yoke base top (76, y±52) the floor underside clears by ≈7 mm vertically at y=−52; OCC overlap checks §2.4 confirm no contact −10…+10° | OK |

### 3.3 Cradle / blaster / camera

| Check | Value | Verdict |
|---|---|---|
| Blaster side clearance in trough (inner ±20.4 vs envelope ±20) | **0.4 mm/side** | Marginal — less than typical FDM tolerance stack across a 40.8 mm trough; real blaster width/rails unverified (§4.1). |
| Blaster bottom (97.5) on cradle floor top (97.5) | 0 contact | OK (rests on floor) |
| Camera-platform underside (262.5) to blaster top (262.5) | **0.0 mm over a 100×40 mm contact patch (x±20, y−82…18)** — disclosed in `verification.json:424` but not treated as a risk there | **FAIL-adjacent**: zero-clearance slide-in; any blaster top protrusion (rail, sight) interferes; blocks top loading; leaves no room for camera underside hardware (§4.5). Raising the shelf directly breaks the height budget (camera top already 295.5, tilt-sweep max 296.74, limit 300) — needs a stack redesign, not a tweak. |
| Camera bottom (266.5) to blaster top | 4.0 mm (the platform thickness) | OK as stated |
| Camera (94 wide) on platform (100) | 3 mm/side edge margin; body y −17…+7, lens cylinder to y+11, z-top 289 < body top 295.5 | OK for the assumed C920-class box; real C920 foot/clip not modeled |
| Platform screws (y −76/−62, x ±25.4) into mast-pad insert holes (depth 7.2 from 262.5, pad 250…262.5) | M3×8: tip 258.5, 4.0 mm into insert | OK if M3×8 specified; heads protrude ~1 mm above platform (cbore 2 deep vs ~3 socket head) — clear of camera footprint (y−17…7) |
| 1/4″-20 tripod hole Ø6.6, underside counterbore Ø12.4×1.6 | Remaining web 2.4 mm | **Hardware FAIL**: any screw head/nut under the platform needs ≳1.6 mm depth *below* 262.5 — exactly where the blaster top contact is. See §4.5. |

### 3.4 Yoke / left pivot — FAIL joint found by probe

- **Yoke-to-turntable bolts: no holes exist in the turntable.** `YOKE_BASE_BOLTS`
  (−22,±47), (16,±49) sit at r = 51.9/51.5, outside the turntable slot span (r32…47).
  Probe test (Ø3.4 cylinder through the disc at each bolt XY): overlap with the
  turntable solid = 54.5 mm³ = π·1.7²·6.0 exactly — i.e. **solid disc at all four
  positions; no clearance hole, no insert hole, no thread modeled**. A screw from
  the yoke-base top would have to self-tap 6 mm of printed disc (unmodeled, weak);
  a through-bolt+nut below the disc would land on the lazy-susan annulus
  (OD r50.8; bolt r51.5 is 0.7 mm from its edge) and the deck. **This joint cannot be
  assembled as modeled. FAIL.**
- Edge web at (16,±49): hole edge to base edge (y=52) = 52−49−1.7 = **1.3 mm** — also
  too thin for an M3 head/washer (Ø5.5–7). The (−22,±47) pair has 3.3 mm.
- 608ZZ pocket Ø22.0 × 7.0 deep in an 8 mm cheek leaves a **1.0 mm** outer skin
  (with the Ø8.7 through-hole in it). `research/` recommends Ø22.3–22.5 printed
  allowance; Ø22.0 exact is a hard press that will likely need force/splitting risk
  on the 1 mm skin — coupon test mandatory (implementer's own comment says so).
  Bearing ref (x −37…−30) sits flush with the cheek inner face; spacer
  (x −30…−25.4, OD14, Ø8.4 hole, ring 2.8 mm) correctly bridges to the cradle arm.
- Pivot-bolt head: modeled head Ø14 × 3.8 in a Ø14.5×3.8 counterbore with only
  1.2 mm of arm web left behind it (arm 5 mm). Standard M8 socket/button heads
  (Ø13–14 × 5–8 high) and ISO flat heads (Ø16) **do not fit** that counterbore;
  any protrusion >0.4 mm from the cradle inner face (x=−20.4) would hit the
  blaster envelope face (x=−20). Hardware is effectively unspecified/nonstandard.
  Ref shank (26.2 mm under head-seat) is also shorter than its "M8×30" label —
  a real M8×30 would protrude ~5–6 mm past the nut (envelope-safe at
  x≈−53…−54, but docs must use the real bolt, not the ref).

### 3.5 Base electronics fits (envelope-model level)

- LiPo 105×33×24 in tray inner 108×36 (1.5 mm/side), top 38 vs deck underside 52:
  OK, but pack protrudes 10 mm above the 14 mm tray wall and **no wire-exit notch**
  exists — XT60 must drape over the wall; end gap inside tray is only 1.5 mm/side.
- Adapter bosses (Ø8, pitch 48.8×28.8, Ø3.4 through floor) align with
  `ADAPTER_ENV`; heads would sit under the floor (no counterbore modeled there).
- ESP32/ alarm strap slots in the floor are positioned just outside the modeled
  board footprints — plausible for zip-ties, **but** the ESP32 envelope sits flat
  on the floor (z14) while real DevKit header pins protrude ~8.5 mm below the PCB
  (`research/component_dimensions.md`): docs must mandate standoffs/\"pins-through-slots\"
  — not modeled.
- E-stop body (Ø30×82, y −96…−14) clears adapter (y≥−3.3), tray and pan servo;
  panel hole Ø22.5 in 4 mm wall is within the Schneider 1–6 mm panel range.
  Rocker cutout 19.4×22 matches Bulgin DP panel cutout. Fuse-holder envelope
  (x70…88, y39…83) has **no mount feature** anywhere near it — it floats in the check.

## 4. Hardware / design realism — FAIL as documented

(`docs/` is empty; everything below is either contradicted by the modeled geometry
or simply absent and must be decided/documented before a build.)

### 4.1 Blaster interface (highest real-world risk)

- The modeled blaster is a **featureless 220×40×165 box**. `research/` warns the
  Nightingale 1.0 "220×165×40" figure is likely body-only: magazine-in-grip,
  rails, trigger guard and grip protrude beyond it (Nightingale 2.0 with-mag
  height is quoted 242 mm in the same research). Against a flat cradle floor at
  the box bottom, a magazine-in-grip would collide with the floor except at the
  two strap slots (x −15/+14, y −64/+74 — not a magazine well). **The envelope
  must be re-measured on the purchased unit with magazine fitted before printing
  the cradle** (research §1.6 protocol).
- **Trigger access:** the cradle encloses the plausible trigger zone on three
  sides — floor below (z97.5), pivot arms at x −25.4…−20.4 / +20.4…+23.9 for
  y ±42, z 93.5…206 (0.4 mm from the blaster sides, no aperture), side walls to
  z136. There is no modeled trigger/rev-control keep-out or cut-out. Manual
  firing (the only firing mode) therefore cannot be verified and, as modeled,
  is very likely blocked on both sides/underneath. This needs a physical
  grip/trigger measurement and a firing-side aperture (or blaster repositioning)
  — a geometry change, not a documentation fix.
- Blaster retention is by straps through slots at y −64/+74 (side slots
  z107…115, floor slots) — plausible, but the strap path over the top is
  obstructed mid-body by the camera platform contact (§3.3); docs must draw the
  actual strap routing.

### 4.2 Servo mounting access (assembly-sequence conflicts)

- **Pan M2 screws:** bracket M2 holes (8.3/32.75, ±10.25) have **no corresponding
  holes in the base floor** — probe overlap at all four XY = full floor slice
  (15.2 mm³), vs 0.0 at the four bracket-M3 positions (holes exist, with underside
  counterbores). In-situ driving of the pan-servo M2 screws from below is
  therefore impossible; the only sequence is pre-assembling servo→bracket below
  the tab plane, then dropping the unit in — after which the bracket M3 screws
  must be driven **from below through the floor counterbores in the 10 mm foot
  gap** (ball-end/low-profile driver, horizontal). Possible, miserable, and
  undocumented. Either add aligned floor access holes or document/test the
  preassembly sequence.
- **Tilt M2 screws:** heads are counterbored from the cheek **inner** face
  (x25.4…27.4). The near pair (z188.3, y±10.25) lies directly behind the cradle
  right arm (x20.4…23.9, y±42, z≤206) with a 1.5 mm axial gap — no driver can
  reach it once the cradle is in place. The far pair (z209) is only 3 mm above
  the arm top. Driving them before cradle insertion conflicts with horn/boss
  insertion: the horn (x28.6…31.4, Ø19.95) must pass the cheek Ø21 hole
  (0.525 radial) and the boss must enter the same hole from the other side;
  vertical lowering of either is blocked by cheek material above the hole
  (z190.5…226). A consistent sequence exists only as a tight axial-slide
  choreography (cradle shifted −X, lowered, shifted +X; servo+horn slid in
  from +X; M2s driven… still blocked for the near pair). **As modeled, tilt-servo
  fixation is not assemblable in any obvious order.** Redesign options: heads on
  the outer face (web to central hole then 1.59 mm instead of 0.69), scalloped/
  lowered arm top near z188–209, or tab screws from the servo end face.
- Servo tab flanges themselves are **not modeled** in either servo reference
  (pan: case box floats 1.5 mm above the bracket where the tabs belong; tilt:
  case box starts at the tab plane). Tab hole diameter/thread, flange thickness
  and screw length into tabs therefore cannot be verified from the CAD.
  The hole patterns used (pan Δ24.45×20.5 offset 8.3; tilt Δ20.7×20.5 offset 8.3,
  M2) come from the measured-stack note in `params.py`; generic web sources in
  `research/` conflict (M3 ears, 45.23 pitch) — **caliper-verify the purchased
  STSs before printing brackets/cheeks**.
- Horn-screw access: pan hub screws (deep Ø6.2×13.4 counterbores) are reachable
  from the top only **before** the yoke base (covering x−38…31.4, y±52 at z70)
  is placed; tilt horn screws are reachable from the cradle inner face only
  **before** the blaster is loaded (driver passes through the empty tray at
  x<20.4). Both sequences must be documented; neither is.
- Pan centre screw: 0.2 mm recess clearance (§3.1) risks the hub not seating on
  the horn face if the screw sits 0.2 proud — increase recess depth to ≥2.5.

### 4.3 Lazy-susan mounting

Modeled as a plain annulus (OD101.6/ID56.7×7.94) between two identically-slotted
plates (8 radial slots r32…47, w4.6, every 45° in both deck and turntable).
Real 4″ lazy-susans have maker-specific hole patterns (research §2.1: measure the
purchased unit); angular alignment of bearing holes to slots at every 45° is
assumed, not verified. Screw heads/washers for this joint are unmodeled: from
above they'd clash the yoke base (z70 contact, slots partly underneath it);
from below they'd have to be flush/countersunk in the bearing plates themselves
(top gap to turntable is 0.06 mm). **Mounting method, screw size (#6/M4?), head
style and pattern must be measured and documented; adjust slot angles if needed.**

### 4.4 Cable routing (unmodeled; geometric red flags)

- Pan plugs exit downward through the floor well, bottom at z7.4 — only 7.4 mm
  above the table and 2.6 mm below the floor underside. Servo wires exiting the
  plug must bend ~90° inside the 10 mm foot gap; typical bend radius will pinch
  against the table/floor. Verify real plug exit direction; consider side-exit
  well or taller feet. (The claimed "10 mm cable gap" is the foot height; usable
  space below the protruding plugs is 7.4 mm.)
- Tilt-servo cable: plug at (73.8, ~0, ~194) at pan 0. Straight-line to the deck
  cable hole (80,−60,54) is 152 mm, +31 mm inside to the ESP32 area — already
  >180 mm before any service loop; pan rotation ±120° at r≈74 mm needs ≈155 mm
  of loop travel. **Stock 15 cm servo pigtails are insufficient**; an extended
  flex loop across the pan joint must be specified and pinch-checked at ±120°.
- Webcam USB: camera (0,−5,~280) → down the rear masts (tie holes exist at
  z216/230/242 — good) → across the tilt joint → across the pan joint → ESP32 USB
  or the +X wall hole (100,−60,30). Rough route ≥310 mm *excluding* both service
  loops. Loop volumes at both joints are unmodeled and unchecked against the
  cheek/turntable/deck.
- Deck cable hole Ø10 at (80,−60) is over the ESP32 footprint edge (x27.9…82.2,
  y−66…−38) — cables dropping there must clear the board/USB connector; the USB
  wall hole (y−60, z30, Ø12) is 8 mm off the ESP32 centreline (y−52): docs must
  state which short edge of the actual board carries USB and align it.

### 4.5 Camera mount hardware

Underside counterbore Ø12.4×1.6 at the tripod centre sits 0.0 mm above the
blaster top over the full contact patch (§3.3): a 1/4″-20 screw head, captive
nut, thumbscrew or heat-set insert under the platform has nowhere to go unless
the blaster top has a local recess (none modeled) — or the mount uses a
top-inserted stud (head then hidden under the camera body, which must have a
matching recess). Real C920-class tripod socket position/depth and the body
bottom contour are unverified assumptions (94×24×29 flat-bottom box). Resolve
before printing the platform; height budget leaves only 3.3 mm of tilt-sweep
headroom for any raise.

### 4.6 Printing realism

- **Turntable hub-up flip — PASS.** `build.py` flips it plate-down, hub up:
  flat disc face on the bed, vertical hole walls, radial slots through,
  counterbore cavities opening at the bed with 13.4 mm ceilings over Ø6.2
  (bridgeable). Caveat: the M3 head seat is the printed cavity ceiling —
  expect ±0.3 mm seat scatter against a 2.0 mm engagement budget; and the
  0.8 mm web at the hub bottom (§3.1) is a first-layer-adjacent thin wall.
- **Yoke:** printed base-down, cheeks up. The Ø21/Ø22 horizontal holes are
  tunnel overhangs in vertical plates — upper arcs will droop without support,
  directly consuming the 0.5 mm radial clearances. No support/orientation
  strategy is documented (test coupon for the 608 pocket is mentioned in a
  code comment only).
- **Cradle:** floor-down. The Ø20 boss is a horizontal cylinder cantilevered
  4.7 mm from the right arm — its upper half is unsupported; expect support
  scars on a mating-adjacent face or a re-orient/print-on-side decision.
  Pivot-arm plates are vertical (YZ) at 3.5–5 mm thick: layer direction vs
  tilt bending load must be addressed in print settings (research recommends
  PETG, ≥4 perimeters — not yet in any doc).
- Base plates/shell/deck/bracket/platform/feet orientations are all flat,
  support-free and sensible; underside counterbores open at the bed.
- No part exceeds a 210×210 usable bed (§2.5).

### 4.7 Hardware not modeled (affects every clearance claim)

No screw, insert, washer, nut (except the M8 pivot ref), cable, strap, or
lazy-susan internal geometry is modeled. Each joint's real stack (head height,
washer, thread engagement, protrusion) is therefore outside the collision
checks. Known consequences already in §3: tilt-horn screw type, pivot-bolt
head, yoke bolts (no holes), lazy-susan heads, camera screw, foot attachment
(feet are modeled as loose discs merely touching the floor underside — glue vs
screw unspecified), fuse-holder retention, ESP32 standoffs. `check_static` and
`build.py` overlap claims must be quoted with this scope attached (§5.2).

## 5. Are `verification.json` / `static_collision_report.json` supported?

### 5.1 Supported (for the modeled shapes)

Reproduced exactly in the scratch copy (§1): all volumes, print dims, watertight
flags, bed fits, static and endpoint-tilt bboxes, the listed clearance arithmetic
(0.4 / 0.53 / 0.5 / 18.38 / 6.35 / 2.0 / 3.7 / 7.4 / 10.0 / 0.0 / 4.0 — all recompute
correctly from `params.py`), and the static pairwise result (29 shapes, 40 pairs).
`static_collision_report.json` is byte-identical after rerun.

### 5.2 Not supported / scope limits (must be stated wherever these files are cited)

1. **Threshold:** overlaps ≤2 mm³ are invisible to both checkers; touching-face
   interference (zero volume) and <2 mm³ screw-tip/edge intrusions pass silently.
2. **Envelopes, not parts:** blaster, webcam, servos (no tabs), lazy-susan (no
   holes/plates), ESP32 (no pins), e-stop/rocker (no collar/terminals) are boxes
   and cylinders. "No overlap" ≠ "real parts fit".
3. **Sampling:** `build.py` checks tilt only at −10/0/+10° and never rotates pan;
   my denser checks (§2.2–2.4) found no new collisions but a 0.04 mm larger
   Z-max and a combined pan+tilt extent (248.53) that the stored report does
   not mention. Pan/tilt limits in the JSON (`tilt_limit_deg`, `pan_soft_limit_deg`)
   are parameter echoes, not enforced hardware/firmware limits.
4. **Omitted from moving group:** pivot spacer and pivot bolt are treated as
   static in `build.py`. Geometrically harmless (coaxial with the tilt axis,
   hence rotation-invariant), but unstated.
5. **Preview STL** is not watertight (§2.5) — the JSON's `all_stls_watertight`
   covers only the 10 printed parts and must be quoted that way.
6. **OCC padding:** stored bboxes are +0.06 mm/side vs true geometry (§2.1) —
   immaterial to pass/fail here (margins ≥3.3 mm at home) but the combined
   pan+tilt margin is only ~1.5 mm, where padding/sample choices matter.
7. `shelf_bottom_to_blaster_top_mm = 0.0` is recorded neutrally; as a fit claim
   it is a *contact*, not a clearance — docs must present it as such (§3.3).
8. `pan_plug_bottom_to_table_mm = 7.4` is the plug's Z coordinate assuming a
   perfectly flat table at Z=0 and feet fully compressed — nominal only.

### 5.3 Exact contents the missing docs must contain

`docs/` is empty. README / BOM / printing / assembly / safety documents cannot be
written from the CAD alone without inventing facts; they must contain at least:

**README / design-intent facts**
- Envelope evidence exactly as measured here: static 200.0×222.0×295.5;
  tilt ±10° sweep 245.31 (Y) × 296.74 (Z-max at −8°); combined pan±120°+tilt±10°
  worst 248.53 and max radius 124.27 — with the caveat that margins over real
  protrusions are ≤1.5 mm at tilted blaster corners.
- The 32×22 cm list base-plate conflict and its resolution (200×200 R24 base);
  all reference-part identities and *assumed* dimensions (Nightingale 1.0
  220×165×40 box; C920-class 94×24×29 @ (0,−5), lens to y+11; STS3215 measured
  stack ±15.9 tabs, horn +18.7, screw +20.2, idler −18.3, plugs −26.5, hole
  patterns as in `params.py:61-82`; lazy-susan 101.6/56.7×7.94; 608ZZ 8×22×7),
  each flagged "verify by caliper on purchased unit" with the specific measuring
  list (blaster with magazine: length/width/height, grip & trigger keep-outs,
  top rail height; servo tab pattern, flange thickness, plug exit direction;
  lazy-susan hole pattern/thickness; webcam socket position/depth and bottom
  contour; ESP32 pin protrusion and USB edge; LiPo actual size ±3 mm).
- Tilt ±10° and pan ±120° are *software* limits to be configured in the
  STS3215s (the servos rotate unlimited); horn spline indexing procedure so
  servo-zero = CAD level (blaster/camera level at tilt 0).
- Manual firing only: no trigger actuator; eye protection, backstop/target,
  pinch points at pan/tilt joints.

**BOM (per joint, with the derived lengths/styles — and the open items resolved)**
- Printed: 10 unique parts, 13 instances (foot ×4, pivot_spacer ×1, others ×1);
  preview STL explicitly "do not print".
- Fasteners/inserts per joint computed from the CAD: deck→shell M3 (seat 53.5,
  M3×8 into top inserts; floor→shell M3×10 into bottom inserts — verify against
  chosen insert length 5.7 in 6.7-deep holes); pan bracket M3×4 from below
  (floor counterbore Ø6.4×2.2); **pan servo M2×4 — length/thread open pending
  tab measurement**; **tilt servo M2×4 — access redesign open (§4.2)**; pan horn
  M3×6 socket ×4 (Ø6.2 cbore, 2.0 engagement); **tilt horn M3×10 ISO-10642
  flat-head ×4 exactly (not socket-head)** or redesign; **yoke→turntable —
  currently impossible, redesign required (§3.4)**; lazy-susan screws — pattern,
  size, head style open pending measurement; camera platform M3×8 ×4 into mast
  inserts; 1/4″-20 camera screw/nut/insert — underside-space resolution open
  (§4.5); M8 pivot bolt + washer + nyloc — low-profile head spec open (§3.4),
  real length (ref shank understates M8×30); 608ZZ ×1 (Ø22 pocket — coupon);
  lazy-susan ×1; straps ×2 with routing (§4.1); feet ×4 attachment method;
  fuse holder retention; ESP32 standoffs for header pins; LiPo tray/strap and
  XT60 exit over tray wall; heat-set insert sizes per hole (M3 Ø4.0 holes
  modeled) and installation temperature method from the insert vendor.

**Printing**
- Orientation per part as generated by `build.py:50-71` (incl. turntable
  hub-up flip and its counterbore-ceiling caveat; pivot-spacer rotation),
  support requirements/decisions for yoke horizontal holes and cradle boss
  (§4.6), material/wall/infill profile *as actually tested* (research recommends
  PETG ≥4 perimeters — must be confirmed by coupons, not asserted),
  hole-tolerance coupons (M3 inserts, 608 pocket, horn Ø21/Ø20 interfaces,
  trough width), bed-fit table (§2.5), and the note that stored print dims
  include +0.06 OCC padding.

**Assembly (sequence is load-bearing — §4.2)**
- Step order satisfying the access constraints: servo→bracket preassembly and
  underside M3 driving in the 10 mm foot gap (or redesigned access holes);
  tilt servo/cheek/cradle axial-slide sequence *as redesigned*; pan horn
  screws before yoke placement; tilt horn screws before blaster loading;
  blaster loading direction given the platform contact (front slide-in at
  zero top clearance, or redesign); camera screw installation given §4.5;
  lazy-susan screw heads/flushness; cable routes with measured lengths and
  service loops at pan (±120°, ≈155 mm loop travel at r74 for the tilt cable)
  and tilt joints, pan-plug bend in the under-floor gap (§4.4); USB alignment
  (ESP32 edge ↔ wall hole ↔ deck hole); torque/thread-locking notes for the
  2.0 mm (pan) and 1.65 mm (tilt) horn engagements.

**Safety / electrical (from the component list, none of it in the CAD)**
- LiPo handling/charging only in the fire-resistant bag, external to the turret;
  fuse sizing rationale vs servo stall (2×2.7 A) + blaster load (list start 5 A
  may nuisance-trip — test); e-stop DC rating (XB5AS8442 NC contact — relay/
  contactor caveat for breaking 12.6 V motor current, per research); rocker
  rating at DC; 12.6 V full-charge vs FE-URT-2 12 V TTL limit and ESP32
  3.3 V ↔ STS3215 TTL level-shifting (bench-config vs in-turret drive);
  eye protection for everyone nearby; manual-trigger-only operation with
  flywheels until trigger accessibility is physically verified (§4.1);
  pinch/crush hazards at pan and tilt joints under servo torque.

## 6. Required repairs, ranked

**S1 — blockers (resolve before printing structural parts for assembly)**
1. **Yoke→turntable joint (§3.4):** add real holes/inserts in the turntable at
   the yoke bolt pattern (or move the pattern into the r32…47 slots / enlarge
   the disc joint), and fix the 1.3 mm edge web at (16,±49). No fastener can
   currently connect yoke to turntable.
2. **Blaster truth + trigger access (§4.1):** measure the purchased Nightingale
   1.0 with magazine (height/width/grip/trigger/rails/top contour); add a
   magazine clearance and a firing-side trigger aperture to the cradle, or
   reposition the blaster. Re-check the §2.3 corner margins with the real
   envelope (+2 mm/side per research protocol).
3. **Servo screw access (§4.2):** pan — add aligned floor access holes or
   prove/test the preassembly + 10 mm-gap driving sequence; tilt — redesign
   M2 head side/access (outer-face heads or arm scallop) and address the
   0.69 mm counterbore web (outer-face heads improve it to 1.59 mm).
4. **Camera platform/blaster-top contact (§3.3/§4.5):** resolve the 0.0 mm
   contact + underside tripod hardware inside a 3.3 mm height budget
   (e.g. side-rail platform with a raised centre bridge, or lowering the
   stack) — a mm-for-mm trade that must be re-verified against §2.2/§2.3.

**S2 — major (resolve before powered assembly)**
5. Lazy-susan pattern/heads: measure purchased bearing, set slot angles and a
   flush head style; accept or close the 0.06 mm turntable gap deliberately.
6. Cable system (§4.4): plug exit/bend at the pan servo, tilt-cable and USB
   service loops across both joints, measured cable lengths (stock 15 cm
   pigtails insufficient for the tilt run), USB/ESP32 alignment.
7. Horn hardware specification (§3.2): exact tilt flat-head spec + seat-shape
   fix (conical countersink instead of flat counterbore), thread-locking for
   1.65/2.0 mm engagements; deepen pan centre-screw recess (0.2 → ≥1 mm clear).
8. Pivot hardware (§3.4): specify a real M8 head that fits Ø14.5×3.8 without
   protruding into the blaster (or deepen the counterbore into a thicker arm),
   and coupon the Ø22.0 608 pocket (target Ø22.3–22.5 per research).

**S3 — minor / documentation**
9. Thin webs to coupon-test: cheek M2 0.69, cradle cbore 0.75, pan hub 0.8,
   boss OD 1.3, bracket windows; connector-bay 0.1 mm window margin; plug
   0.5 mm margin.
10. Printability: support/orientation decisions for yoke holes + cradle boss;
    turntable counterbore-ceiling seat scatter vs engagement budget.
11. Small fits: ESP32 standoffs, LiPo XT60 exit notch, fuse-holder retention,
    foot attachment, adapter screw heads, strap routing drawing.
12. Write the §5.3 documents; label the preview STL non-printable; quote all
    `verification.json` claims with their §5.2 scope.

## 7. Evidence index

- Reruns (scratch copy): `build.py` 33.6 s wall / 18.7 s internal, exit 0;
  `check_static.py` 25.8 s, exit 0, byte-identical report. Originals SHA-256
  unchanged before/after audit.
- Independent scripts/outputs were kept outside the project
  (`/tmp/opencode/audit_calc.py`, `audit_indep.py`, `audit_pan.py` and logs);
  key numbers are reproduced inline above so this report stands alone.
- Not verified (no evidence available in-tree): physical dimensions of any
  purchased part; servo tab geometry; blaster internal/grip/trigger geometry;
  lazy-susan hole pattern; cable bend radii; printability on a specific
  printer/material; firmware limit enforcement; torque/mass/CG adequacy of
  the STS3215s against the real blaster+camera (tilt axis at envelope centre
  is favourable, but real CG offset is unmeasured).
