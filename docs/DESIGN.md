# Design Description — ORCAS-Inspired 12 V Foam-Dart Turret

## 1. Purpose, scope and non-goals

This is the mechanical design package for a **camera-guided, manual-firing foam-dart turret** built around the 26-item “Camera-Guided Foam Turret: Component List (12 V version, final list)”. It is inspired by the public ORCAS turret (audited in `research/orcas_firmware_audit.md`, `orcas_software_hardware_audit.md`) and by the `turret-sim` project, but it is a new measured-envelope design sized to a hard limit of **300 mm high × 250 mm long × 250 mm wide**.

Included: editable CadQuery source, printable STLs, per-part and assembly STEP, 26-item BOM accounting, and printing/assembly/safety instructions. **Not included:** vision or PID firmware, a firing actuator, a trigger servo, a slip ring, or manufactured drawings for purchased parts. Firing remains purely manual.

**Critical reality check:** the CAD uses conservative reference envelopes, not solid models of the purchased blaster, webcam, servos, lazy-susan bearing, battery or adapter. The design is therefore a *verified reference-envelope design* that must be checked against measured hardware before final structural printing. Never quote “0 overlaps” without the scope limits in §7.2.

## 2. Coordinate system and hard envelope

- Origin: on the floor under the pan axis, at the centre of the base footprint.
- **+X** = right (battery/fuse side), **+Y** = forward/muzzle, **+Z** = up. All dimensions in millimetres in `cad/params.py`.
- Hard envelope: **H ≤ 300, L(Y) ≤ 250, B(X) ≤ 250**. The 250 mm length is also why the list's nominal 320 × 220 mm base cannot be used as written.

### 2.1 Measured/reference envelopes implemented

| Item | Reference used in `cad/parts_ref.py` | Status |
|---|---|---|
| Blaster (item 19) | Worker Nightingale 1.0 **220 (Y) × 165 (Z) × 40 (X)**, axis at Z = 173 | **Verify by caliper with magazine/rails fitted**; box is featureless and excludes trigger, grip, magazine protrusion, top rail/sight |
| Webcam (item 2) | Logitech C920-class 94 (X) × 24 (Y) × 29 (Z), centre (0, −5), lens +Y to y = +11, top at Z = 294.5 | Verify actual body, cable exit, clip/foot and tripod socket |
| Servos (item 5/6) | 2 × Feetech STS3215 measured axis-frame stack: tab planes ±15.9 from axis; case ±14.4; horn top +18.7; centre-screw top +20.2; idler boss −18.3; plug bottoms −26.5; horn M3 holes PCD14 at 45° diagonals (±4.95, ±4.95); top M2 pairs at 8.3 and (8.3 + 20.7), across ±10.25; bottom M2 pairs at 8.3 and (8.3 + 24.45), across ±10.25 | Caliper-verify purchased STS3215: tab flange thickness and hole pattern/thread, plug exit direction, horn contents and spline index. Web sources conflict on tab pattern; model uses measured-stack values in `params.py` |
| Lazy susan (item 7) | 4-inch round pressed-steel bearing, OD 101.6, ID 56.7, thickness 7.94, plain annulus | Verify actual hole pattern, plate thickness, ball-track clearance and screw size |
| 608ZZ (item 9) | 8 × 22 × 7 mm | Standard; verify real OD for coupon fit |
| LiPo (item 11) | 3S 2200 mAh, 105 × 33 × 24 mm | Verify pack size ±3 mm and lead exit; CAD tray inner 108 × 36 mm, walls 14 mm |
| Adapter (item 4) | Feetech FE-URT-2 envelope 55.8 × 36.6 × 11.5, 4 mounting holes on 48.8 × 28.8 pitch | **Voltage caveat:** TTL side rated 4.8–12 V, below 12.6 V charged 3S. Buy an adapter explicitly rated ≥12.6 V or use FE-URT-2 only for bench configuration and drive the bus from ESP32 with level shifting |
| E-stop (item 16) | Schneider Harmony XB5AS8442 class, Ø40 head, 12 protrusion, Ø30 body × 82 deep, 1 NC | Verify exact contact block DC rating; see safety chain in §6.4 |
| Rocker switch (item 15) | Bulgin 8600-series DPST, 19.4 × 22 cut-out, 14 × 22 × 20 body | Verify exact switch DC rating and bezel/body depth |
| ESP32 (item 3) | 54.3 × 27.94 × 10 mm envelope | Add insulated standoffs for header pins; verify USB edge orientation |
| LiPo alarm (item 13) | 40 × 26 × 11 mm | Strap/zip-tie to floor slots |
| Fuse holder (item 14) | 44 × 18 × 16 mm envelope located right of battery tray | Actual round holder up to Ø16; retained with zip tie or optional saddle; no printed mount |

## 3. Base-plate conflict and base architecture

The list says “Base plate, about 32 × 22 cm, with rubber feet” (item 10). A 320 mm dimension violates the 250 mm maximum length/width. The conflict is resolved explicitly by shrinking the footprint to a **200 × 200 mm rounded square (R24)**. This still contains the 4-inch lazy susan, pan servo, battery tray, adapter, ESP32, alarm and fuse holder, fits a 220 × 220 mm bed in separate pieces, and leaves 50 mm width / 28 mm length envelope margin at level.

- **Feet (×4):** Ø22 × 10 mm printed TPU/PLA pads at (±84, ±84); optional adhesive rubber pads underneath. They touch the underside of the base floor and must be bonded with VHB tape/epoxy or otherwise retained. The 10 mm height provides an **under-floor cable routing gap** (usable gap under the pan connector plugs is only 7.4 mm).
- **Base floor:** z = 10–14 (4 mm plate) with integral battery tray (inner 108 × 36 × 14 high, XT60 lead notches in both end walls), four adapter stand-off bosses (5 mm high), ESP32/alarm tie slots, M3 corner holes with underside Ø6.4 × 2.2 counterbores, four pan-bracket M3 mounting holes with underside counterbores, **four Ø2.4 pan-servo M2 access holes**, the under-servo cable well (x = 10.7–30.3, y = ±10.3), and a **Ø12 cable re-entry grommet hole at (0, −30)** from the under-floor route into the electronics cavity.
- **Shell:** z = 14–52, 4 mm wall, four internal Ø10 bosses with Ø4.0 × 6.7 deep heat-set insert holes at top and bottom. Rear panel carries E-stop Ø22.5 cut-out at x = −40, z = 34 and rocker 19.4 × 22 cut-out at x = +40, z = 34 with a 1.5 mm inner recess (2.5 mm panel). Side walls carry five 5 × 18 mm vent slots per side in the forward half and a Ø12 USB grommet hole through the +X wall at y = −60, z = 30.
- **Top deck:** z = 52–56, central Ø56 clearance for pan horn/hub, eight radial lazy-susan slots (r = 32–47, w = 4.6, every 45°), four corner fixing holes with Ø6.4 × 2.5 top counterbores, **Ø10 cable pass hole at (90, −50)** (radius 103, outside the turntable radius 88 and clear of the ESP32 plan), and two Ø3.4 cable tie anchor holes at (72, −60) and (80, −68).

## 4. Motion stack-up

### 4.1 Pan axis (vertical)

| Feature | Z (mm) | Notes |
|---|---:|---|
| Base floor underside / top | 10 / 14 | 10 mm feet create under-floor gap |
| Pan bracket | 14–18 | 4 mm plate, six mounting/M2 holes, T-window |
| Pan servo bottom-tab plane | 18.0 | Idler boss extends to 15.6 (2.4 below tab into window) |
| Pan servo case | 19.5–48.3 | 3.7 mm below deck underside (52) |
| Pan connector plugs bottom | 7.4 | Through floor/bracket window; only 7.4 mm above table |
| Pan servo horn | 49.8–52.6 | Horn face/top at 52.6, centre-screw top 54.1 |
| Top deck | 52–56 | Central Ø56 clearance; horn Ø19.95 sits inside with 18.38 radial clearance to bearing ID |
| Lazy susan bearing | 56–63.94 | 4-inch bearing |
| Turntable plate | 64–70 | Ø176 disc; **0.06 mm gap** above bearing top is deliberate and tight |
| Turntable hub | 52.6–70 | Ø44; 6.35 mm radial clearance to bearing ID; central recess Ø9 × 2.5 deep from hub bottom clears pan centre screw by 1.0 mm |
| Yoke base | 70–76 | Bolted to turntable with **4 × M3×12** screws through clearance holes into captive hex-nut pockets in the turntable underside |

Pan servo fixation: bracket bottom-tab M2 holes and matching floor access holes are Ø2.4, allowing **4 × M2×12** screws to be inserted from below the base through the floor and bracket into the servo bottom tabs (8 mm clamp + nominal 4 mm thread; M2×10 fallback gives 2 mm if pilots bottom). Window margins: the **floor well** x = 10.7 clears the pan connector plug by only **0.3 mm at x-min** (0.5–0.7 mm on other plug sides); the bracket window clears plugs by ≥0.5 mm (0.7 y) and the connector bay by 0.4 mm at the end / 1.0 mm in y. The bay/well are tight: check for print flash or trim.

Turntable-to-horn: four M3×6 socket-head screws in deep Ø6.2 × 13.4 counterbores from the turntable top. Under-head clamp is 4.0 mm to horn top at 52.6 and nominal thread engagement is **2.0 mm** (tip at 50.6; horn bottom 49.8). This is the design ceiling for M3×6: no longer screw is possible, and torque must be modest with medium threadlocker. The counterbore seat is a printed ceiling, so expect ±0.3 mm seat scatter; check engagement. The pan horn holes are assumed at (±4.95, ±4.95); verify the supplied horn before printing.

Yoke attachment repaired from the first audit: the old bolts at r ≈ 51.5–51.9 had no holes and sat on the bearing edge with a 1.3 mm edge web. The final pattern is `(-33.5, ±47.5)` and `(27.5, ±47.5)` (radii 58.1 and 54.9 mm). The turntable has matching Ø3.4 through holes plus downward-opening **M3 hex-nut pockets**, 5.8 mm across flats × 2.5 mm deep. With an M3×12 screw from the top of the yoke base and the nut captured in the pocket, the screw tip is **flush with the turntable underside at Z = 64.0** (2.5 mm below the pocket closed end at Z = 66.5); the screw passes through the full 2.4 mm nut. Without a head washer tip = 64.0; with a 0.5 mm washer tip = 64.5. The nut/washer envelope clears the bearing OD (r = 50.8) by ≥ 0.74 mm radially (conservative ≥0.59). No washers under the nut are needed; a thin washer under the screw head is optional but consumes 0.5 mm thread.

### 4.2 Tilt axis (horizontal along X)

The tilt axis was lowered from Z = 180 to **Z = 173** to create a 6 mm gap between the blaster envelope top (Z = 255.5) and the camera platform underside (Z = 261.5). This provides space for the camera mounting screw head and protects against modest top-rail protrusions without increasing the overall height.

| Feature | Value (mm) | Notes |
|---|---:|---|
| Tilt axis | X = 47.3, Z = 173.0 | Right servo drives; left 608ZZ idles |
| Right STS3215 top-tab plane | X = 31.4 | Servo body X = 32.9–61.7; idler end 65.6; plug end 73.8 |
| Right yoke cheek | X = 25.4–31.4 | 6 mm thick; Ø21 central hole |
| Tilt horn | X = 28.6–31.4, Ø19.95 | Radial clearance to cheek hole: **0.525 mm** |
| Tilt servo M2 holes | y = ±10.25, z = 181.3 (near) and 202.0 (far) | Cheek clearance Ø2.4; inner-face counterbores Ø4.0 × 2.0 deep, radial M2 web 0.69 mm to Ø21 hole — coupon/gentle torque |
| Cradle right coupler boss | Ø20, X = 23.9–28.6 | Radial clearance to cheek hole: **0.50 mm** |
| Cradle right arm | X = 20.4–23.9 | Tapered compact arm; 1.5 mm axial gap to cheek |
| Left cradle arm | X = −26.0 to −20.4 | 5.6 mm local thickening for M8 countersink; 0.8 mm clearance to left cheek during axial cradle insertion |
| 608ZZ pocket | Ø22.3 × 7.0 deep from inner face of left yoke cheek | 1.0 mm outer skin remains; coupon-test fit; 1 mm wall behind bearing with M8.7 through hole |
| Pivot spacer | OD12 × 4.0 long, Ø8.4 bore | X = −30.0 to −26.0; contacts 608ZZ **inner race only** |
| M8 pivot bolt | **M8×30 ISO 10642 countersunk flat-head** in 90° conical seat (opening R8.0 at X = −20.4 to R4.2 at X = −24.2, depth 3.8) | 1.8 mm material behind seat; nominal shank tip X = −50.4; M8 flat washer + M8 nyloc nut outboard of yoke. **Seat assumes exact 90° and head height ≈3.8; a typical ISO head (dk16, k≈4.4) may seat ≈0.38 mm proud, leaving ≈0.02 mm to the modeled blaster face at X=−20** — verify the actual screw before assembly; envelope-safe |
| Tilt horn screws | 4 × **M3×10 ISO 10642 flat-head** in 90° conical seats | Seat opens at inner arm face X = 20.4; under-head clamp 6.55–6.7, nominal engagement **1.65–1.8 mm**; tip at X ≈ 30.4 (1.0 clear of horn back/tab plane 31.4). **Do not substitute socket-head screws**: they cannot seat in the 90° cone (wedge ~3.2 mm at rim), sit ≈2.7 mm proud into the tray/blaster space, and alter clamp/engagement |
| Cradle floor | Z = 86.5–90.5 | Blaster bottom at 90.5; 4 mm floor |
| Trough side walls | Z = 86.5–129.0 | 42.5 mm tall, x = ±(20.4 outer/inner); blaster side clearance **0.4 mm/side** |
| Tilt limits | **±10°** | Software/servo limit to configure; not enforced mechanically by CAD |
| Pan soft limit | **±120°** | Software/servo limit due to cable service loop; no slip ring |

**Compact cradle arms (repaired from audit):** the old full rectangular arms (y ±42, z to 206) enclosed the blaster sides and blocked the near tilt-servo M2 screws. The final arms are tapered supports rising from the trough walls: half-width 28 mm at wall top to 14 mm at z = 196, with the right arm top at 196 mm so the far M2 pair at z = 202 has 6 mm vertical driver access. The near pair at z = 181.3 is reached from the inboard side through **Ø4.2 driver/head relief holes** in the right arm. Near-pair access requires a driver/bit ≤Ø4.2 and is only available **before the blaster is loaded** (best: install all four tilt M2 screws before fitting the cradle; shaft access from inboard overlaps the blaster volume once installed). Do not enlarge these holes without checking the 1.17 mm web to the horn conical seats. The arm profiles are self-supporting when printed upright (outline narrows upward). Side walls stop at 129 mm to open the trigger-hand region above; real trigger/magazine geometry remains to be checked on the physical blaster.

The right cheek inner-face M2 counterbore leaves a **0.69 mm web** to the Ø21 central hole for the near pair. This is a printable but inspectable feature: use PETG, avoid elephant-foot and over-extrusion, and do not over-torque M2 screws (small pilot engagement). M2×8 is the nominal screw (4 mm into tab/pilot); M2×6 is the fallback (2 mm) if tab pilots are shallow. Verify tab flange thickness, pilot depth and hole pattern.

### 4.3 Cradle, camera platform and camera

- Cradle floor spans Y = −88 to +100 and X = −25.4 to +23.9. The blaster reference overhangs the floor by 22 mm at the rear and 10 mm at the front. Retaining-strap slots: side walls at y = −64 and +74, z = 100–108 (5 mm wide), plus paired 5 × 15 mm slots through the floor at x = −15 and +14. Use two hook-and-loop straps; route over the blaster top through the 6 mm platform gap at y = −64 and freely over the top at y = +74.
- Rear camera masts at Y = −82 to −56 rise from the floor to mounting pads (left x −30.4 to −20.4; right x 20.4 to 30.4; pad Z = 249.0–261.5). Each pad has two Ø4.0 × 7.2 deep M3 heat-set insert holes at (x = ±25.4, y = −76 and −62). M3×8 screws from above clamp the separate camera platform (2.0 mm counterbored clamp + ~6.0 mm into insert). Three Ø4 webcam-cable tie holes through each mast at y = −70, z = 216/230/242.
- Camera platform: 100 × 100 × 4 mm, Z = 261.5–265.5, spanning Y = −82 to +18. It is a separate print and can be removed/replaced independently. Four M3 holes with Ø6.2 × 2.0 top counterbores; central **Ø6.6 through hole with Ø12.4 × 1.6 underside counterbore** at camera centre (0, −5) for a 1/4"-20 camera screw.
- Camera body sits directly on the platform: bottom Z = 265.5, top Z = 294.5, lens cylinder to y = +11 at Z ≈ 280. The camera platform underside clears the blaster envelope top by **6.0 mm**. A 1/4"-20 screw inserted from below has room for its head (e.g. button head 2.7 mm or socket cap 4.2 mm) in the recess/gap; choose screw length to give **4.5 ± 0.2 mm protrusion** above the platform top per ISO 1222, or use the actual webcam clip/mount. Verify the real C920-class socket, bottom contour and cable exit; if the camera has only a clip, print a side clamp using the platform edges instead of relying on the tripod hole.
- Stack clearances: platform underside is **6.0 mm** above the blaster envelope top (255.5 → 261.5); platform is 4 mm thick, so platform top is **10.0 mm** above blaster top; the camera sits directly on platform top (bottom 265.5, top 294.5 at level). At tilt the rear-top edge rises to ~295.6 (see §5).

## 5. Envelope and collision verification evidence (current build)

Run `python3 cad/build.py` and `python3 cad/check_static.py`. Current `verification.json` reports OCC bounding boxes including ~0.06 mm/side tolerance padding. The independent auditor recomputed exact geometry; both are quoted here:

| Condition | Exact/independent | `verification.json` (padded) | Margin to limit |
|---|---|---|---|
| Static level | 200.00 × 222.00 × 294.50 mm (X × Y × Z) | 200.12 × 222.06 × 294.53 | 50.0 B / 28.0 L / 5.5 H |
| Tilt ±10° endpoint sweep | Y = 245.31, Zmax ≈ 295.68 (dense max near −8°) | 200.12 × 245.31 × 295.64 at −10° | **~4.69 L / ~4.32 H** |
| Combined pan ±120° + tilt ±10° (independent analytic/OCC, updated for final axis/platform) | worst axis-aligned extent ≈ **248.5 mm**; max plan radius **124.27 mm** | not stored by `build.py` | **~1.5 mm extent / 0.73 mm radius** |

**Tilt-sweep height check:** at tilt −8° the rear top edge of the webcam rises slightly above the level top and above the −10° endpoint; use the dense-sweep number (~295.6–295.7) as the governing value. Any real camera/cable/rail protrusion beyond the reference boxes consumes the remaining ~4.3 mm height and ~1.5 mm combined-motion length margin.

**Collision results:** `verification.json` reports 0 moving-vs-static overlaps > 2 mm³ at −10°, 0°, +10°; `static_collision_report.json` reports 29 shapes, 40 bounding-box-overlap pairs tested, **0 flagged > 2 mm³, 0 errors**. The final independent re-audit (`verification_independent_final.md`) confirms 0 flagged overlaps >2 mm³ at dense tilt, pan spots, and combined spots, recomputes static/dense-tilt/combined envelopes, and verifies the repaired hole/driver probes. Combined worst extent is **248.53 mm** (margin 1.47 mm) and max plan radius **124.27 mm** (margin 0.73 mm).

### 5.1 What those results do and do not mean

1. Overlap threshold is 2 mm³; touching faces and tiny <2 mm³ intrusions pass silently.
2. Blaster, webcam, servos, bearing, electronics and switches are **envelopes** (boxes/cylinders), not detailed parts. Servo reference omits the tab flanges; blaster omits trigger, grip, magazine and rails; lazy susan omits holes and ball track.
3. `build.py` samples tilt only at −10/0/+10° and does not rotate pan. The independent auditor's denser checks found no collisions, but combined pan+tilt margin is only ~1.5 mm. `tilt_limit_deg` and `pan_soft_limit_deg` in the JSON are parameter echoes, not enforced firmware limits.
4. The pivot spacer and pivot bolt are held static in `build.py`'s moving-vs-static check. They are coaxial with the tilt axis, so rotation is invariant, but this is a modeling simplification.
5. `stl/turret_assembly_preview.stl` is a multi-body preview (not watertight, not printable). `all_stls_watertight` covers only the 10 printed part STLs.
6. Screws, inserts, nuts, washers, cables, straps and the blaster trigger are **not modeled** in the interference checks. Joint fits were verified by arithmetic and, for selected holes, by probe cylinders (see §7).
7. `shelf_bottom_to_blaster_top_mm = 6.0` is a real modeled gap for the reference box only. The real blaster top contour must be measured.
8. `pan_plug_bottom_to_table_mm = 7.4` assumes a flat table at Z = 0 and uncompressed feet; it is nominal.

## 6. Mechanical/electrical interfaces

### 6.1 Pan/tilt servo and horn indexing
Both STS3215 bus servos have unlimited rotation unless limited in their own settings/firmware. **Tilt ±10° and pan ±120° are software limits to configure and verify**; the mechanical structure does not include hard stops. Before fixing the horns:
1. Bench-configure each servo ID/baud and set its limits; center the tilt servo at the CAD level pose (blaster/camera level when pitch = 0).
2. Fit the supplied 25T horn at the index that makes the blaster/camera level at the commanded zero; verify the four horn holes align with PCD14 diagonals in the CAD (turntable and cradle). If the supplied horn has a different hole pattern, drill/tap or source a compatible horn before final assembly.
3. Confirm horn screws and centre screw do not bottom in the servo case. Pan horn uses 4 × M3×6 socket head; tilt horn uses 4 × M3×10 ISO 10642 flat head only.

### 6.2 Cable routing and service loops (unmodeled in collision checks)
- **Pan servo cable:** plugs hang downward to Z ≈ 7.4 below the bracket/floor window. Route the wires sideways in the 7.4 mm usable under-floor gap, back to the **Ø12 floor cable hole at (0, −30)**, and up into the base cavity to the adapter/ESP32. Fit a rubber grommet or wrap and strain-relieve. Verify the real plug wire exit direction and bend radius; if it cannot bend in 7.4 mm, use a low-profile right-angle connector or carefully relieve the plug moulding — do not crush wires under the servo.
- **Tilt servo cable:** plug exits at X ≈ 73.8 near Z ≈ 181–188 on the pan-rotating yoke. A short straight run to the deck hole is already ~150 mm; stock 15 cm STS3215 pigtails are **insufficient** for the required service loop. Make or buy a **30–50 cm** extension/splice, dress it along the right cheek/yoke, and form a flexible loop above the top deck that can sweep pan ±120° without pinching on the turntable, deck, cradle arms or yoke. Pan soft limit is ±120° precisely to bound this loop.
- **Webcam USB cable:** route from the camera down the rear masts, through the three Ø4 tie holes in each mast at Z = 216/230/242, form a slack loop across the tilt joint (for ±10°), then across the pan joint and down through the top-deck Ø10 hole at (90, −50) into the base. A 1.5–2 m long flexible USB cable/extension (items 3, 25) is sufficient; stock short pigtails may not be. Exiting the base through the ±X wall USB hole at y = −60, z = 30 requires keeping the cable clear of the ESP32 (whose USB edge should face ≈ +X and be aligned toward y ≈ −60) and adding a grommet.
- **Voltage/level safety:** see §6.4 and `docs/SAFETY.md`. The ESP32 is 3.3 V logic; the STS3215 half-duplex TTL data line needs the correct bus adapter or a level-shifting circuit with common ground.

### 6.3 Electronics placement inside the base
- **LiPo tray:** pack footprint 105 × 33 mm in a 108 × 36 mm tray, walls 14 mm high, floor Z = 14; pack top ≈ Z = 38, below deck underside 52. Pack sits 10 mm above wall top: secure with a hook-and-loop strap through/around tray or add a non-conductive pad/lid. XT60 lead notches in both X end walls allow wires to exit; fuse the positive lead close to the battery.
- **Adapter:** four stand-off bosses at X/Y pitch 48.8 × 28.8, boss top Z = 19; 4 × M3 screws from under the floor (heads in the 10 mm under-floor gap) or threaded into adapter hardware. Confirm adapter mounting holes match and the adapter is rated for ≥12.6 V (see table §2.1).
- **ESP32:** place on the right-front area (envelope centre 55, −52) using **nylon standoffs/insulating pad** so header pins do not short to the base plate; tie through the four floor slots around it. USB cable exits to the +X wall hole; do not mechanically load the USB socket without strain relief.
- **Battery alarm:** strap/zip-tie through slots at (72, −2) and (72, 32); plug into balance lead; keep audible.
- **Fuse holder:** place in the right-rear floor zone (x 70–88, y 39–83), held with a zip tie through nearby slots or a dab of neutral-cure silicone; verify actual holder diameter/length before closing. Keep fuse accessible for replacement.
- **Rocker switch and E-stop:** rear panel cut-outs at x = ±40, z = 34. E-stop body extends 82 mm inward and clears the adapter by ~10.7 mm; switch body extends ~20 mm inward. Panel thickness at rocker is 2.5 mm via internal recess; E-stop 4 mm wall is within the Schneider 1–6 mm panel range (verify your exact device). Wiring and DC ratings are covered in `docs/SAFETY.md`.

### 6.4 Power and safety chain (design intent; full details in SAFETY.md)
`3S LiPo (+) → main fuse (start 5 A; verify actual load) → manual DPST cutoff switch → E-stop safety loop / contactor or DC-rated cut-off → servo bus & blaster supply`, with battery negative/common ground return. The E-stop NC contact must **not** directly break servo/blaster stall current unless the exact contact block is DC-rated for it (the modeled XB5AS8442 NC block is not). Use its NC contact to control a properly rated DC contactor/relay (with flyback diode on coil) or selector, and verify that pressing E-stop removes all motive power. LiPo charging is external only.

## 7. Verification caveats and open items

**Final independent re-audit status:** `verification_independent_final.md` — **CONDITIONAL PASS** as a CAD+docs package. All first-audit S1 geometry blockers are repaired, artifact/source consistency and dense/combined envelope probes pass; remaining conditionals are hardware measurements, sub-mm fit coupons, the tight combined margin and verification of the purchased M8/M3 countersunk heads.

### 7.1 Resolved in the final revision (relative to the first independent audit)
- **Yoke→turntable joint:** new moved bolt pattern, Ø3.4 turntable through-holes and M3 captive hex-nut pockets; bearing clearance ≥0.59 mm; fasteners specified (M3×12 + nut, threadlocker).
- **Pan M2 access:** added four Ø2.4 holes through the base floor aligned with the bracket and servo bottom tabs; M2×12 from below specified.
- **Tilt M2 access:** compact tapered cradle arms, arm top lowered to 196 mm, Ø4.2 near-pair relief holes; all four M2 axes have unobstructed driver paths from the inboard side (probe-checked). Replaced flat counterbore with 90° conical seats for ISO 10642 flat-head horn screws.
- **Camera platform/blaster contact:** tilt axis lowered to Z = 173, shelving gap raised to 6 mm; camera screw head space now exists and tripod protrusion target specified. Reference-box top contact eliminated.
- **Pan centre-screw recess:** deepened to 2.5 mm (1.0 mm nominal clearance above screw top).
- **Pivot spacer/bearing:** spacer reduced to OD12 × 4.0 long (inner race only); 608ZZ pocket enlarged to 22.3 mm for coupon-tested FDM press fit; left arm thickened locally to 5.6 mm (X = −26.0 to −20.4) with a 90° conical seat for an **ISO 10642 M8×30 countersunk flat-head** (opening R8.0 at inner face to R4.2 at depth 3.8, 1.8 mm material behind seat). During cradle insertion the 3.2 mm axial shift leaves 0.8 mm clearance to the left cheek inner face.
- **Cable re-entry/deck hole:** added Ø12 floor grommet hole at (0, −30); moved top-deck cable hole to (90, −50) clear of ESP32 plan and turntable; cable routing/service-loop requirements documented.
- **Foot/screw protrusion:** specify M3×8 button-head corner screws (head height 1.65 mm < 2.2 counterbore) so heads do not protrude into feet; feet must be bonded.
- **Fuse holder:** reference height corrected to 16 mm; retention documented.
- **Battery leads:** XT60 exit notches added in both battery-tray end walls.

### 7.2 Open hardware-verification items (must be closed before final printing/powered operation)
1. **Blaster measured envelope and trigger/magazine access (highest risk).** The Nightingale 1.0 220 × 165 × 40 mm figure is likely body-only. Measure length, width, height, grip, magazine, top rails/sights and trigger location with magazine fitted. Real features may collide with the cradle floor/trough/arms or break the ~1.5 mm combined pan/tilt margin. The compact arms and lowered walls open the side region, but **manual trigger access is not proven** without the physical blaster. Trim/cut apertures or reposition the blaster after measuring; re-run CAD checks. Do not operate with flywheels until trigger accessibility is physically verified.
2. **Servo geometry.** Caliper-verify STS3215 tab flange thickness, M2 hole pattern/thread, horn face and hole pattern, plug exit direction and pigtail length. Web references conflict with the measured stack; brackets/cheeks assume the values in `params.py`.
3. **Lazy susan.** Measure OD/ID/thickness, hole pattern, plate thickness and necessary screw length/head style. Align to the 8 radial slots or adjust slot angles; ensure screws do not hit the ball track. The 0.06 mm turntable-to-bearing-top gap is extremely tight; deburr/face the printed underside or add controlled clearance if needed.
4. **Adapter voltage and bus wiring.** Select an adapter explicitly rated ≥12.6 V or implement ESP32 direct TTL drive with level shifting; FE-URT-2 TTL side is only 4.8–12 V.
5. **E-stop/switch/fuse ratings.** Verify exact contact block DC breaking capacity and use contactor/relay if needed; measure actual current (two servo stalls plus blaster) and choose main fuse/wire protection; 5 A may nuisance-trip.
6. **Camera socket/mount.** Verify real C920-class body, bottom contour, 1/4"-20 socket, clip, lens position and cable exit; select camera screw length/washer to achieve 4.5 ± 0.2 mm protrusion and check head clearance in the 6 mm gap. If no socket/clip mismatch, design a side clamp.
7. **Cables.** Verify bend at pan connector in 7.4 mm gap; source 30–50 cm tilt-servo extension and long flexible USB cable; form and physically sweep service loops through ±120° pan / ±10° tilt with power off, checking for pinch points.
8. **Print/tolerance coupons.** Test 608ZZ pocket Ø22.3, M3 heat-set inserts in Ø4.0 holes, Ø21 cheek clearance around horn/boss, Ø2.4 M2 clearance, Ø3.4 M3 clearance, 1/4"-20 camera hole, and trough width 40.8 mm. Check thin webs: 0.69 mm near cheek M2 counterbore, 0.75 mm boss horn-hole web, 0.8 mm hub web. Choose material/settings that produce clean holes and no over-extrusion.
9. **Torque and structural adequacy.** Tilt and pan are driven through 2.0 mm (pan) and ~1.65–1.8 mm (tilt) horn thread engagements; use medium threadlocker, avoid over-torque, and check PETG layer strength. CG offset of the real blaster+camera and servo torque margins are not measured; full-height mast/cradle heights are 175 mm print and may need slow speeds.
10. **Electronics mounting.** Add nylon standoffs/insulation for ESP32 headers, battery retention, fuse-holder retention, feet bonding, and grommets for all cable pass-throughs.

## 8. Rebuild and reproducibility

`python3 cad/build.py` (~20 s here) regenerates every printed STL/STEP, full-assembly STEP, preview STL and `verification.json`. `python3 cad/check_static.py` (~20–30 s) regenerates `static_collision_report.json`. The design is parametric through `cad/params.py`; some local features (strap-slot z positions, tie-hole z positions, nut-pocket detail, arm taper fractions) remain in the part functions and must be edited there if the stack is changed substantially.

All 10 printed STLs are watertight, winding-consistent and single-body; all fit a 220 × 220 × 250 mm bed (largest: base 200.1 × 200.1 × 18; cradle 60.8 × 188.0 × 175.0; yoke 69.4 × 104.0 × 156.0; turntable 176.1 × 176.2 × 17.5). STEP assembly contains 31 solids (29 shapes plus separate body/head solids for E-stop and body/bezel for rocker). The preview STL is not watertight and is not a print file.
