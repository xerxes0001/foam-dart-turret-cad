# Final Independent Re-Audit — ORCAS Foam-Dart Turret CAD (post-repair)

> **Historical scope note (added for the auto-fire upgrade):** This independent audit covers the **pre-auto-fire manual-firing CAD package** (commit `3f7cdc5`: 29 shapes / 40 static pairs, no trigger actuator or firing control). Its geometry verdict is retained as a historical record but does **not** verify the integrated trigger-servo bracket, MG90S envelope, fire-enable module, firmware or host software added by the auto-fire upgrade. For the auto-fire self-check and open gates, see `verification_autofire.md` and `docs/AUTOFIRE.md`.

**Role/method:** independent verifier (different model from implementer). No project files
modified: reruns/probes ran in `/tmp/opencode/final/copy` + scratch scripts; original
SHA-256 set re-verified unchanged at the end. Docs/JSON treated as claims, not evidence.
Threshold note applies throughout: overlap checks flag only **>2 mm³**; touching faces and
<2 mm³ intrusions pass silently; refs are envelopes, screws/cables/straps unmodeled.

## Verdict summary

| # | Area | Verdict |
|---|------|---------|
| 1 | Rerun / artifact↔source consistency | **PASS** |
| 2 | Repair-by-repair vs first audit (§S1–S3) | **PASS with conditionals** — all S1 geometry blockers fixed; margins/webs below |
| 3 | Envelope (static / dense tilt / combined pan+tilt) + collisions | **PASS (modeled boxes)** — combined margin only 1.47 mm |
| 4 | Hole/driver-path probes | **PASS** (conditions in §4) |
| 5 | Docs (README + 5 docs, 26-item BOM) | **PASS with minor corrections** — coverage complete; small stale/inaccurate items §5 |
| 6 | Overall | **CONDITIONAL PASS as a CAD+docs package; NOT cleared for powered build until hardware items §6b are closed on physical parts** |

## 1. Rerun verification — PASS

`python3 cad/build.py` in copy: exit 0, 35.5 s wall (internal 21.9 s vs stored 19.0 s;
parsed JSON otherwise **identical**). All 10 parts valid B-rep, watertight, bed-fit;
moving-vs-static >2 mm³ = 0 at −10/0/+10°. `python3 cad/check_static.py`: exit 0, 26.5 s,
**byte-identical** report (29 shapes, 40 pairs, 0 flagged). All 11 STLs byte-identical;
10 per-part STEPs identical except `FILE_NAME` timestamp; assembly STEP geometry-identical
(import both: valid, 31 solids, vol 2,852,303.2 mm³, bbox 200×222×294.5; only timestamp +
colour-entity ordering differ). New `ref_pivot_bolt` cone is in the artifacts: single solid,
vol 2,823.5 mm³, bbox X −50.4…−20.42, cradle/pivot-bolt overlap 0.000 (undersized cone
7.85→4.1×3.75 inside seat cone 8.0→4.2×3.8). Independent trimesh: 10 printed STLs
watertight/winding/single-body, volumes match JSON ≤0.1 mm³; preview STL not watertight
(217 bodies) — correctly flagged non-printable in docs.

## 2. Repair-by-repair (first-audit findings)

| Prior finding | Now | Evidence (independent) |
|---|---|---|
| Yoke→turntable: no holes, r51.5, web 1.3 | **PASS** | Bolts (−33.5,±47.5) r58.12, (27.5,±47.5) r54.89. Ø3.4 through-probe vs turntable **0.000** ×4; hex-pocket tool vs turntable 0.000; yoke edge webs 2.8/2.2 mm; pocket min radial 51.54 → **0.74 mm** clear of bearing OD r50.8 (docs' ≥0.59 conservative, true). M3×12 seat76→tip64.0 flush disc underside, nut (AF5.5, h≈2.4) in 5.8AF×2.5 pocket (corner r3.35>3.0) |
| Pan M2: floor solid, no access | **PASS** | Ø2.4 probes (z4…24) vs floor **and** bracket = **0.000** ×4; head (Ø3.8×2 @z8–10) vs floor 0. Clamp 8.0 (seat10→tab18); M2×12 eng. 4.0 |
| Pan window/plug margins | **CONDITIONAL (minor)** | Bracket window: plug 0.5/x-min, 0.7/y; bay 0.4/end, 1.0/y. **Floor well x10.7: plug margin only 0.3 mm** (docs claim 0.5 min, DESIGN:61 — inaccurate). Ref-servo vs floor/bracket overlap 0 |
| Tilt M2: arm blocked driver | **PASS pre-blaster-load** | Shaft r1.5 (x20.4–25.4) vs cradle/yoke 0.000 all 4; head r1.9 passage through Ø4.2 relief vs cradle 0.000; head seated in Ø4 cbore vs yoke 0.000. Far pair z202: shaft bottom clear of arm top196 by 4.5. **Caveat:** shaft from x15 overlaps blaster ref 35.3 mm³ — access exists only before blaster loading (docs' best-practice order), tool shaft must be ≤Ø4.2 through relief |
| Relief-hole webs | **CONDITIONAL (as documented)** | Relief→boss r10 web **1.09**; relief→nearest horn cone (r3.0) web **1.17** (matches DESIGN:90); cheek cbore→Ø21 web unchanged **0.69** |
| Horn seats flat cbore→cone | **PASS (specify exact screw)** | Seat cone Ø6→Ø3.4×1.3 (90°) cut verified (tool overlap 0). ISO M3 flat-head (dk6,k1.65): flush-ideal tip30.4/eng.1.8; realistic cone-slope seating +0.13 proud → tip30.27/eng.**1.67**, clear of horn back 1.13 — docs' 1.65–1.8/30.4 correct. Socket-head prohibition conclusion stands, stated mechanism does not (§5) |
| Camera platform contact 0.0 | **PASS (box)** | Axis Z173: blaster top255.5, shelf261.5 → **gap 6.0**; camera top level 294.5. Tripod: Ø6.6 probe 0.000; recess Ø12.4×1.6, web above 2.4. Head bottoms seated@263.1: button h2.7→gap4.9, cap h4.2→3.4, 1/4″ cap h6.35→**1.25** clear of blaster top; head probes vs platform/blaster 0 |
| Pan centre recess 0.2 clear | **PASS** | Depth2.5 → ceiling55.1 vs screw top54.1 = **1.0**; probe 0 |
| 608 pocket Ø22.0/1mm skin; spacer OD14 | **PASS (coupon still req.)** | Pocket Ø22.3×7.0, skin1.0; Ø22 bearing probe vs yoke 0.000 (0.15 radial modeled). Spacer **OD12×4.0, bore Ø8.4**, ring1.8, X−30…−26; vs 608/bolt/cradle overlaps 0 |
| M8 pivot: head didn't fit Ø14.5×3.8 | **CONDITIONAL** | New 90° seat R8.0→R4.2×3.8 in 5.6 arm (material behind 1.8) verified cut; ref cone consistent. **But** a real ISO10642 M8 head (dk16,k≈4.4, cone slope≈0.909) seats ≈**0.38 proud** → head face ≈−20.02 vs modeled blaster face −20 = **0.02 gap**. Seat assumes an exact-90°, k≈3.8 head. Docs say verify angle/height (good) but ASSEMBLY:59 "flush/recessed" overstates |
| Arm/cheek insertion | **PASS** | Shifted (−3.2 X) cradle vs yoke overlap **0.000**; left arm −29.2 vs cheek inner −30 = **0.8 gap**; boss face 25.4 tangent cheek inner plane opposing Ø21 void. Final position overlap 0 |
| Cable holes | **PASS** | Floor grommet Ø12@(0,−30) probe vs floor/bracket 0 (rim tangent bracket edge y−24; gap to ESP32 plan 2.0). Deck Ø10@(90,−50): r103.0, inner edge 98.0 → **10.0 clear of turntable r88**, 2.85 plan-clear of ESP32 (x≤82.15); probe 0 |
| Fuse height / tray notches / feet+corner heads | **PASS** | Fuse env 44×18×**16** (top30, 22 clear of deck). Tray end-wall notches cut (z22–29, y cy±6) clear of pack (overlap 0). Corner: button head Ø5.7×1.65 in Ø6.4×2.2 cbore → bottom10.55, recessed 0.55 above floor underside, no foot clash; deck button heads recessed 0.85 |
| Thin webs 0.69–0.8, trough 0.4, bearing gap 0.06 | **CONDITIONAL (unchanged, documented)** | Recomputed: cheek0.69, boss-cbore0.75, hub0.8, trough0.4/side, turntable↔bearing0.06. All flagged in docs with coupon requirement |
| Compact arms / trigger | **CONDITIONAL (hardware-open)** | Arms now trapezoid (half28@z128→14@z196, top196), walls to129: geometrically more open, dense/pan overlaps still 0. Trigger/magazine access still **unproven** — docs correctly mandate physical verification (§6b) |

## 3. Envelope & collisions (independent recomputation) — PASS, tight combined margin

- **Static (STEP import, exact):** 200.00×222.00×**294.50**, margins X50.0/Y28.0/H5.5.
- **Dense tilt step1°:** sweep union **200.00×245.31×295.68**; Z-max at −8° (295.68,
  matches docs), Y-max at ±10°. Margins: **X50.0, Y4.69, H4.32**.
- **Combined pan±120°+tilt±10° (step2°, tessellated moving verts + static bbox):**
  worst extent **248.53 mm** (margin **1.47**), max plan radius **124.27** (margin **0.73**
  to Ø250). Exact blaster-box diagonal √(40²+245.31²)=248.55 confirms. Docs' 248.5/124.27
  are **still correct** for the lowered axis (blaster is axis-centred; relative geometry unchanged).
- **Collisions:** dense tilt overlaps (−10/−5/0/5/10°) 0 flagged; pan spots
  (tilt0 ±120/±90; combined tilt±10 pan±90/±120) with correct grouping incl. new
  arms/608/pivot-bolt/spacer: **0 flagged >2 mm³**. Scope/threshold caveats §5 apply.

## 4. Probe summary

All independent probes in §2 table: pan-M2 path 0.000 (floor+bracket), yoke holes/pockets
0.000, tilt-M2 shaft/head paths 0.000 (pre-load), tripod through 0.000, deck/floor cable
holes 0.000, insertion-shift overlap 0.000, trough/blaster overlap 0. No probe found a
remaining solid-material blockage. Remaining probe flags are the conditionals in §2
(floor-well 0.3 plug margin, M8 realistic-head seating, pre-load-only tilt-M2 path).

## 5. Docs audit — PASS with minor corrections (no geometry-blocking errors)

**Coverage complete:** README + DESIGN/BOM/PRINTING/ASSEMBLY/SAFETY all exist.
BOM §1 has **exactly 26 rows (1–26)**; base 32×22 conflict resolved (200×200 R24);
every §5.3 first-audit item covered: envelope margins, software limits + horn indexing,
manual-only firing/PPE/target, joint-by-joint fastener lengths (BOM §3 — spot-recomputed:
floor/shell M3×8 tip20.2/hole20.7, deck M3×8 tip45.5/hole45.3, bracket M3×10 tip22.2/nut,
pan M2×12, tilt M2×8 [clamp4+eng4], yoke M3×12, platform M3×8 tip255.5 — all consistent),
print orientation incl. turntable flip/supports/coupons, load-bearing assembly order
(pan-horn screws before yoke; tilt-M2 before cradle best practice; horn screws before
blaster; feet bonding), cable loops (tilt 30–50 cm extension, USB 1.5–2 m, pan bend caveat),
LiPo bag/external charging, fuse measurement, **E-stop→contactor/relay** (SAFETY §5),
adapter ≥12.6 V, ESP32 3.3 V level-shifting (SAFETY §4), pinch/trigger/PPE.
Stale pre-repair numbers (Z180 axis, 295.5 top, 262.5/266.5 shelf, Ø14.5 pivot, OD14 spacer)
are **not** propagated as current values — only as labelled history.

**Minor inaccuracies to fix (documentation only):**
1. Spacer bore stated **Ø8.6** (DESIGN:82, BOM:55, ASSEMBLY:54); CAD is **Ø8.4**.
2. "Socket heads bottom [into servo]" (README:55, DESIGN:84, BOM:79): with the cone seat a
   Ø5.5 socket head wedges at the cone rim (depth≈0.25), tip≈30.65 <31.4 — it does **not**
   bottom into the servo; correct reasons: cannot seat, protrudes ≈2.7 into tray/blaster space.
3. Pan window margin "0.5 mm minimum" (DESIGN:61): true minimum is **0.3** (floor well, plug x-min).
4. M8 head "flush/recessed" (ASSEMBLY:59): realistic ISO head seats ≈0.38 proud (§2).
5. Yoke screw "tip flush/recessed at pocket floor" (DESIGN:65/BOM:75): tip is flush with disc
   **underside** (64.0), 2.5 below pocket floor (66.5); ASSEMBLY:60 numbers are correct.
6. DESIGN:100 clearance sentence garbled (blaster-top→platform-top is 10.0, not 4).
7. Filament masses stale (BOM:62 spacer 150 vs 230.7, cradle 159,440 vs 155,775.6; total
   987k vs actual 984k — immaterial); "largest Z 188 cradle" (BOM:97, PRINTING:15) vs actual 175.
8. Typos/stale comments: SAFETY:40 "DFST"; "optional M3?" (BOM:86); code comments BLASTER_Z
   "97.5..262.5", CRADLE_FLOOR "97.5", parts_motion "z=130/262.5/1.5 c'bore" (geometry correct,
   comments stale); README:18/DESIGN:114 "pending final re-audit" now superseded by this report.

## 6. Final verdict

### (a) Geometric / CAD / documentation — still conditional (no FAIL)

1. **Combined-motion margin 1.47 mm / radius 0.73 mm** — passes for modeled boxes only;
   any real protrusion at tilted blaster corners breaks it. (Documented.)
2. **M8 head seating** — verify purchased screw k/angle before assembly; if k≈4.4/96° cone,
   expect ≈0.38 proud and ≈0.02 clearance to modeled blaster face (§2). Only open CAD-adjacent risk.
3. **Sub-mm features** — floor-well plug margin 0.3; webs 0.69/0.75/0.8; trough 0.4; bearing gap 0.06;
   horn engagements 2.0 (pan) / 1.67–1.8 (tilt). All documented with coupons/torque limits.
4. **Doc corrections** — §5 items 1–8. None change geometry; fix before relying on docs as AS-BUILT record.
5. Tilt-M2 access is pre-blaster-load and ≤Ø4.2-tool only (docs' order already implies this; state explicitly).

### (b) Hardware measurements inherently still open (docs correctly flag all)

Blaster real envelope with magazine/grip/**trigger access**/top contour (≤6 mm rail allowance
under platform); STS3215 tab pattern/flange/pilot depths + horn PCD14/tapped-vs-through/plug exit;
lazy-susan hole pattern, plate thickness, flush screw style (turntable gap 0.06);
FE-URT-2-class adapter ≥12.6 V rating; E-stop NC DC rating (contactor until proven); fuse sizing
by measured stall current; rocker DC rating; real C920-class socket/clip/bottom contour and
1/4″ screw length for 4.5±0.2 protrusion; pan-plug bend in 7.4 mm gap; tilt/USB service loops
swept ±120°/±10°; 608 pocket + hole coupons on the chosen printer/material; real CG/torque margins.

### Must-fix before printing final parts / powered operation

No further **geometry** repairs are required by this audit. Before first build: (i) close §6b
measurements (blaster first — if its envelope/trigger/magazine differs, re-parameterise and
re-run `build.py`/`check_static.py`); (ii) verify actual M8 flat-head + M3 flat-head screws
against the cone seats; (iii) apply §5 doc corrections when next editing docs.
**Final verdict: CONDITIONAL PASS** — repaired CAD is internally consistent, probe-clean,
envelope-compliant (≤300×250×250 even dense/combined, margins 4.32 H / 4.69 Y tilt-only,
1.47 combined), and docs are complete and materially accurate; powered operation remains
gated on the physical-hardware verifications the docs themselves mandate.
