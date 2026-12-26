# Bill of Materials — 26-Item List + Printed Parts + Fasteners

Unless noted, dimensions/stack-ups are in `cad/params.py` (mm). Items marked **verify** are representative off-the-shelf choices whose real dimensions must be caliper-checked before final printing. Prices/vendors are intentionally not quoted.

## 1. Complete 26-item list accounting

| # | List item (verbatim intent) | Qty | Selected reference / disposition | Where it goes / notes |
|---:|---|---:|---|---|
| 1 | Laptop (runs detection) | 1 | Any laptop able to run the camera/vision/control stack; **external host, not enclosed** | External USB host for webcam and ESP32; no CAD envelope. Not needed for mechanical build. |
| 2 | 1080p USB webcam | 1 | **Logitech C920-class** body 94 (X) × 24 (Y) × 29 (Z), lens +Y, top Z = 294.5. **Verify** actual model, clip/foot, socket, cable exit | Sits on camera platform, centre (0, −5), lens forward. Reference box only. |
| 3 | ESP32 development board and USB cable | 1 | Espressif ESP32-DevKitC V4-class, envelope 54.3 × 27.94 × 10 | Right-front base floor at ≈(55, −52); use nylon standoffs/insulating pad; USB edge toward +X wall hole (y = −60, z = 30). Controller only. |
| 4 | Serial bus servo adapter, rated ≥12.6 V | 1 | Envelope representative **Feetech FE-URT-2** (55.8 × 36.6 × 11.5, 4× holes on 48.8 × 28.8) | **Open voltage requirement:** FE-URT-2 TTL side is documented 4.8–12 V, below 12.6 V charged 3S. Buy an adapter explicitly rated ≥12.6 V, or use FE-URT-2 only for bench configuration and drive STS3215 bus directly from ESP32 with a 3.3 V↔TTL level shifter/common ground. Envelope is on four base bosses. |
| 5 | Feetech STS3215 servo, 12 V version | 2 | Feetech STS3215 12 V, 25T spline; measured stack in `params.py` | Pan: axis vertical at base centre on 4 mm bracket. Tilt: right side, axis X = 47.3, Z = 173. **Caliper-verify** tabs, horn, plugs, hole pattern. |
| 6 | Servo cables and horns (check servo box) | 2 sets | Supplied horn, centre screw and pigtail per servo; verify contents | Model assumes four M3 horn holes on PCD14 diagonals (±4.95, ±4.95). **Tilt pigtail needs 30–50 cm extension/splice**; stock ~15 cm insufficient. Buy/source compatible horns or drill/tap if supplied pattern differs. |
| 7 | Pan bearing or small turntable | 1 | **4-inch round pressed-steel lazy susan**, OD 101.6 × ID 56.7 × 7.94 thick | Between top deck (56–63.94) and turntable (64–70). **Verify** hole pattern/thickness; align to eight radial slots (r 32–47, every 45°). Flush/low-profile mounting screws supplied with bearing; do not hit ball track. |
| 8 | Pan-tilt bracket and blaster cradle (metal, plywood or 3D-printed) | 1 set | **3D-printed PETG set** from this repo: yoke, pivot_spacer, cradle_frame, turntable, pan_servo_bracket, camera_platform, plus base prints | See §2 printed parts and `docs/PRINTING.md`. Structural PETG recommended; coupon-test. |
| 9 | Tilt pivot bearing for side opposite servo | 1 | **608ZZ** deep-groove ball bearing, 8 × 22 × 7 mm | Press-fit into left yoke cheek Ø22.3 × 7.0 pocket; printed pivot spacer (OD12 × 4.0) contacts inner race only; M8×30 ISO 10642 countersunk flat-head pivot bolt + M8 washer + M8 nyloc nut. |
| 10 | Base plate, about 32 × 22 cm, with rubber feet | 1 | **Conflict resolved:** list size cannot fit 250 mm limit. Resized to **200 × 200 mm R24 rounded-square base** (base floor + shell + top deck prints) with four Ø22 × 10 mm printed TPU/PLA feet + optional adhesive rubber pads | 200 mm fits 220 bed and 250 envelope; feet bonded with VHB/epoxy. See `docs/DESIGN.md` §3. |
| 11 | 3S LiPo battery | 1 | **Gens Ace-class 3S 2200 mAh, ≈105 × 33 × 24 mm, XT60** | Base tray inner 108 × 36 mm, walls 14 mm, floor Z = 14; pack top ≈ Z = 38. Secure with strap; **verify** actual size ±3 mm and lead exit. Charge externally only. |
| 12 | LiPo balance charger | 1 | Any 3S balance charger with correct LiPo/balance settings; **external** | Not carried on turret. |
| 13 | Low-voltage battery alarm | 1 | 1–8S LiPo buzzer/LED alarm, ≈40 × 26 × 11 mm | Base floor at ≈(72, 15), zip-tied through slots (72, −2) and (72, 32); set for 3S (e.g. 3.3–3.5 V/cell). Verify actual alarm. |
| 14 | Inline fuse holder and fuses (start with 5 A) | 1 set | 18 AWG-compatible inline holder with 5 A fuses (plus 7.5/10 A spares for load testing); envelope ≤44 × 18 × 16 mm | Right-rear floor zone x 70–88, y 39–83; no printed mount — zip-tie/silicone retention. Fuse positive battery lead within ~50 mm of pack. **5 A may nuisance-trip** with 2 servo stalls + blaster; measure actual load and size protection; never bypass. |
| 15 | Power cut-off switch | 1 | **Bulgin 8600-series DPST rocker** (representative), 19.4 × 22 mm cut-out, ≈14 × 22 × 20 mm body | Rear panel at x = +40, z = 34. Use both poles for battery positive/negative where practical; verify DC current rating for load. |
| 16 | Emergency stop button, NC, 12 V DC, 5 A or more | 1 | **Schneider Harmony XB5AS8442** Ø40 head, 1 NC, Ø22.5 cut-out, 82 mm body depth modeled | Rear panel at x = −40, z = 34. **Rating caveat:** exact XB5AS8442 NC contact is not rated to break 12.6 V servo/blaster stall current. Pick a contact block genuinely rated ≥5 A DC at 12 V, or use the NC E-stop contact to pilot a DC-rated contactor/relay that removes battery power. Verify exact part/contact rating and prove E-stop action. |
| 17 | XT60 connectors, 18 AWG power wire, heat-shrink | 1 set | Genuine Amass XT60 pairs (battery + inline harness + spare), 18 AWG flexible silicone wire, adhesive heat-shrink | Battery lead, fuse/cutoff/E-stop/contactor harness, branch to servo bus and blaster supply. 18 AWG acceptable for ~10 A chassis runs; check voltage drop and fuse coordination. |
| 18 | Screws, nuts, spacers, straps, zip ties | 1 set | Detailed fastener/strap schedule in §3 below; M2/M3/M8 hardware, heat-set inserts, washers, nyloc nut, hook-and-loop straps, cable ties, grommets | Fastener lengths are derived from the CAD stack. Buy spares. |
| 19 | Stock foam blaster with its own darts/balls | 1 | **Worker Nightingale 1.0** reference envelope **220 (Y) × 165 (Z) × 40 (X)** | Sits in cradle floor at Z = 90.5, centre on tilt axis (X = 0, Z = 173). **Verify by caliper with magazine fitted** including rails/sights/trigger/grip; inspect trigger access. Manual firing only; no actuator. |
| 20 | Eye protection for everyone nearby | 1 each | ANSI Z87.1 / CE EN166 impact-rated eye protection | **External PPE**, required for anyone in the operating area. |
| 21 | Printed target | 1 | Safe soft target/backstop, printed target sheet; no CAD needed | **External**, placed in front of turret with a safe backdrop and no people/pets nearby. |
| 22 | Batteries for motorised blaster (per manual) | 1 set | As specified by blaster manual (e.g. AA/14500/3S as applicable) | Segregated from turret 3S supply unless manual permits; battery holder/retention checks on real blaster. |
| 23 | Spare darts or balls | 1 pack | Foam darts compatible with blaster | External consumable; inspect for damaged foam/tips. |
| 24 | Camera mount (bracket or 1/4-inch screw) | 1 | **1/4"-20 camera screw + washer** through platform hole, or printed side clamp if camera lacks tripod socket | Platform has Ø6.6 through + Ø12.4 × 1.6 underside counterbore at (0, −5); 6 mm gap below platform above blaster. Target 4.5 ± 0.2 mm screw protrusion above platform top; choose 1/4" or 5/16" screw+washers to suit actual C920-class socket. **Verify actual camera mount.** |
| 25 | Long flexible USB cable/extension for camera | 1 | 1.5–2 m USB-A extension / thin flexible cable | Routes camera → mast tie holes → service loops → top-deck Ø10 hole at (90, −50) → USB wall grommet (y = −60, z = 30) → laptop. |
| 26 | Fire-resistant LiPo charging bag | 1 | LiPo-safe fire-resistant charging bag; **external** | Charge battery outside turret, on non-flammable surface, attended; store pack in bag. |

### 26-item coverage summary
- **External/not enclosed:** 1 (laptop), 12 (charger), 20 (eye protection), 21 (target), 22 (blaster batteries, fitted to blaster on turret), 23 (spare darts), 26 (LiPo bag).
- **Printed by this repo (item 8 set + item 10 base/feet):** 10 unique STLs / 13 instances — see §2.
- **Purchased mechanical/electrical with modeled envelopes or holes:** 2, 3, 4, 5, 6, 7, 9, 11, 13, 14, 15, 16, 19, 24, 25.
- **Purchased wiring/consumables:** 17, 18 plus leads/straps/grommets noted below.

## 2. Printed parts

Material: **PETG** recommended for all structural parts (base floor/shell/deck, pan bracket, turntable, yoke, cradle frame, camera platform); TPU (or PLA) for feet. Quantities from CAD; all STLs print-oriented in `stl/`.

| Part (STL) | Qty | Print dims (mm, incl. OCC ~0.06 padding) | World location / notes |
|---|---:|---|---|
| `foot` | 4 | 22.1 × 22.1 × 10.0 | Under base corners (±84, ±84), Z = 0–10. TPU preferred; bond to base underside. |
| `base_bottom_plate` | 1 | 200.1 × 200.1 × 18.0 | Z = 10–28 including tray walls; base floor 10–14. Underside on bed. |
| `base_shell` | 1 | 200.1 × 200.1 × 38.1 | Z = 14–52 perimeter wall + bosses; rear panel switch/E-stop cut-outs; USB hole. |
| `top_deck` | 1 | 200.1 × 200.1 × 4.1 | Z = 52–56; central clearance, 8 slots, cable hole (90, −50). |
| `pan_servo_bracket` | 1 | 53.0 × 48.0 × 4.0 | Z = 14–18 on base floor; windows for idler/connector. |
| `turntable` | 1 | 176.1 × 176.2 × 17.5 | Z = 52.6–70; printed flipped plate-down, hub up. Plate Z = 64–70; hub down to 52.6. Nut pockets open upward in print orientation. |
| `yoke` | 1 | 69.4 × 104.0 × 156.0 | Z = 70–226; base + asymmetric cheeks, 608ZZ pocket, tilt servo seat, yoke bolt holes. |
| `pivot_spacer` | 1 | 12.0 × 12.0 × 4.0 | X = −30.0 to −26.0; OD12 × Ø8.4 bore; bridge from 608ZZ inner race to left arm. |
| `cradle_frame` | 1 | 60.8 × 188.0 × 175.0 | Z = 86.5–261.5; floor, trough walls to 129, tapered arms to 196, masts/pads to 261.5, camera insert holes. |
| `camera_platform` | 1 | 100.0 × 100.0 × 4.0 | Z = 261.5–265.5; separate shelf; tripod hole and M3 c'bores. |

**Do not print** `stl/turret_assembly_preview.stl`: it is an all-shape visual preview (multiple overlapping bodies, not watertight), not a manufacturing file. `step/parts/*.step` are individual world-position STEP solids; `step/orcas_foam_turret_assembly.step` is the reference assembly (31 solids including separate E-stop/rocker pieces).

### Approx. filament mass (solid-volume lower bound)
Using PETG density 1.27 g/cm³ and 100% infill as a conservative upper bound; actual parts with walls/infill will be lighter. Solid volumes from `verification.json` (mm³): foot 4 × 3753 = 15,014 (TPU); base_bottom_plate 167,600; base_shell 115,045; top_deck 145,193; pan bracket 7,298; turntable 157,652; yoke 180,843; spacer 231; cradle 155,776; camera platform 39,411 → total ≈ 984,100 mm³ ≈ **1.25 kg solid-equivalent**. With typical 4 walls/30–40% infill expect roughly **0.65–0.9 kg** PETG + feet; order at least **1.5 kg PETG** and some TPU/PLA for coupons.

## 3. Fastener and hardware schedule (per joint, derived from CAD)

Heat-set inserts: M3 inserts sized for **Ø4.0 mm × 6.7 mm deep** holes; follow insert vendor's temperature/insertion method. Use brass inserts with length ≈5.7 mm or shorter so they sit inside the hole without protruding into a mating face. Verify by coupon.

| Joint | Fastener / hardware | Qty | Stack / engagement and notes |
|---|---|---:|---|
| Base floor ↔ shell | **M3×8 button-head** screws (ISO 7380; head Ø5.7 × 1.65 fits Ø6.4 × 2.2 counterbore) + M3 heat-set inserts in shell bottom bosses | 4 | From below: under-head at Z = 12.2, clamp floor 1.8 mm, thread into insert from Z = 14; tip Z = 20.2; blind hole ends Z = 20.7 (0.5 clear). **Do not substitute M3×10** (bottoms in blind hole). |
| Top deck ↔ shell | **M3×8 button-head** screws + M3 heat-set inserts in shell top bosses | 4 | From above: under-head Z = 53.5, clamp deck 1.5 mm, tip Z = 45.5; hole bottom 45.3 (0.2 clear). Button head sits flush; socket head (3 mm) protrudes 0.5 mm. |
| Pan bracket ↔ base floor | **M3×10 socket-head** screws + 4 × M3 washer + 4 × M3 hex nut | 4 | From below: head in floor counterbore; under-head Z = 12.2; clamp floor+bracket 5.8 mm; tip Z = 22.2; washer+nut on bracket top Z = 18–20.9; 1.3 mm thread protrudes. |
| Pan servo bottom tabs ↔ bracket/floor | **M2×12** socket/button-head self-tapping screws into servo bottom-tab pilots (fallback M2×10 = 2 mm thread) | 4 | Inserted from **below base floor** through new Ø2.4 floor access holes and bracket holes; 8 mm clamp (floor+bracket) to tab plane Z = 18; nominal 4 mm thread into tabs (tip Z = 22). Verify bottom-tab pilot depth/pattern; drive gently by hand. |
| Pan servo horn ↔ turntable | **M3×6 socket-head** screws + supplied horn; medium threadlocker | 4 | Through deep Ø6.2 × 13.4 counterbores from turntable top; clamp 4.0 mm; **2.0 mm thread** into horn PCD14 diagonal holes; tip Z = 50.6 (horn bottom 49.8). No longer screw possible. Seat is printed ceiling: check engagement and avoid over-torque. |
| Yoke base ↔ turntable | **M3×12 button/socket-head** screws (+ optional M3 flat washer under head) + **M3 hex nut** captive in turntable underside hex pocket; medium threadlocker | 4 | From top through yoke base and turntable clearance holes; nut in 5.8 mm AF × 2.5 mm deep pocket under turntable (closed end Z = 66.5); M3×12 tip is flush with turntable underside Z = 64.0 (64.5 with 0.5 mm head washer), through the full 2.4 mm nut. Nut/pocket clears bearing OD by ≥0.74 mm radially. No nyloc nut (pocket too shallow for nyloc). |
| Lazy susan ↔ top deck and turntable | Bearing-maker-recommended short screws/flush heads (commonly #6 or M4 — **measure bearing and verify**) | 4–8 total | Through the eight radial slots (r 32–47, w 4.6) in deck and turntable; ensure screw tips do not rub the ball track and heads do not lift the turntable. Do not rigidly over-constrain both plates; allow rotation. |
| Pan servo horn centre | Supplied horn centre screw (M3×6 class) | 1 | Top at Z = 54.1; hub recess Ø9 × 2.5 gives 1.0 mm clearance. Verify supplied screw. |
| Tilt servo top tabs ↔ right yoke cheek | **M2×8 socket-head** screws (fallback M2×6 if tab pilots shallow); medium threadlocker | 4 | Inserted from inboard through cheek counterbore Ø4 × 2.0; 4.0 mm clamp to servo tab plane X = 31.4; nominal 4 mm thread engagement (M2×6 gives 2 mm). Access: far pair above compact arm top (Z = 202 vs arm 196); near pair through Ø4.2 relief holes in cradle arm (tool path probe-checked, driver/bit ≤Ø4.2). Access is only with the blaster removed — best to install before fitting the cradle. Do not over-torque (0.69 mm cheek web). |
| Tilt servo horn ↔ cradle coupler boss | **M3×10 ISO 10642 countersunk/flat-head** screws only + medium threadlocker | 4 | Through 90° conical seats opening at inner arm face X = 20.4; under-head clamp ≈6.55 mm, **thread engagement 1.65–1.8 mm**, tip X ≈ 30.4 (1.0 clear of horn back/tab plane). **Not socket-head**: it cannot seat in the 90° cone, sits ≈2.7 mm proud into the tray/blaster space and changes clamp/engagement. Verify horn holes tapped/thread-forming; install before blaster loading. |
| Tilt servo horn centre | Supplied horn centre screw | 1 | Protrudes to X = 27.1 into Ø6.5 cradle centre hole (0.5 radial clearance, 1.5 axial insertion). Verify. |
| Left tilt pivot | **M8×30 ISO 10642 countersunk flat-head** pivot screw + M8 flat washer + **M8 nyloc nut** + printed pivot spacer + 608ZZ | 1 each | 90° conical seat in locally thickened 5.6 mm arm (X = −26.0 to −20.4): R8.0 opening at inner face to R4.2 at depth 3.8, 1.8 mm material behind seat; shank passes arm, 4.0 mm printed spacer, 608ZZ inner ring, 1 mm yoke back wall; washer+nyloc outboard; nominal tip X = −50.4. Verify real flat-head angle/height; do not over-tighten (bearing must turn freely; spacer touches inner race only). |
| Camera platform ↔ cradle mast pads | **M3×8 button-head** screws (or socket head, protrudes ~1 mm) + 4 × M3 heat-set inserts in mast pads | 4 | From above: Ø6.2 × 2.0 counterbore (seat at Z = 263.5, platform top 265.5); clamp platform 2.0 mm to pad top Z = 261.5; tip Z = 255.5. Insert hole Z = 254.3–261.5 (Ø4.0, 7.2 deep); screw enters ~6.0 mm from pad top, through the ~5.7 mm insert with 1.2 mm blind-hole clearance. Heads at y = −76/−62 clear camera footprint (y −17…+7). |
| Camera ↔ platform | **1/4"-20 camera screw** + washer/spacer as needed (1/4" or 5/16" length) | 1 | Through Ø6.6 hole and Ø12.4 × 1.6 underside recess at (0, −5); target 4.5 ± 0.2 mm protrusion above platform top; 6 mm gap under platform for head. Verify actual camera tripod socket/clip; if no socket use printed side clamp (not included). |
| Blaster retention | 2 × hook-and-loop straps (~20–25 mm wide, 0.5–1.0 m) or padded zip ties | 2 | Through side-wall slots at y = −64 and +74 (Z = 100–108) and floor slots at x = −15/+14; route over blaster top (6 mm gap under platform at y = −64; free at y = +74). **Verify trigger/magazine access after fitting straps.** |
| Electronics retention | Zip ties, nylon standoffs/spacers, insulating pad, rubber grommets, VHB tape/neutral silicone | set | ESP32 zip-tie slots (x 35/75, y −68/−36) + 4 nylon standoffs; alarm slots (72, −2/32); adapter bosses; fuse holder retention; LiPo strap/pad; cable grommets at base floor hole and deck/USB holes. |
| Feet | VHB tape / epoxy or neutral-cure silicone | 4 | Feet are plain printed discs; bond top face (Z = 10) to base underside. **Do not use long corner screws that protrude into feet**; corner screws are M3×8 button heads recessed in 2.2 counterbores. Optional adhesive rubber pads on bottom. |
| Wiring/consumables | 18 AWG silicone wire, XT60 pairs, heat-shrink, ring/spade terminals, DC contactor/relay (if needed), inline fuse holder, main switch, E-stop | set | See items 14–17 and `docs/SAFETY.md`. Add flyback diode for relay/contactor coil; fuse holder and E-stop wiring rated for DC. |

### Notes on quantities / spares
- Buy spare M2, M3 and M8 fasteners, washers, inserts, heat-set inserts, and 5 A/7.5 A/10 A fuses. Threadlocker: medium-strength removable (e.g. Loctite 243 or equivalent) for horn/yoke screws.
- Servo horn screw sizes are the least certain part of the list: confirm whether supplied horns have M3 tapped holes, self-tapping holes or different patterns before relying on the M3×6 (pan) and M3×10 flat-head (tilt) assumptions.
- For the 608ZZ pocket, print the yoke (or a local coupon) first and test the real bearing; adjust `LEFT_BEARING_POCKET_D` (currently 22.3 mm) if needed.

## 4. Tools and test equipment
- Calipers (0.01–0.1 mm), small precision screwdriver set (Phillips/hex/2 mm hex for M2), M2/M3 hex keys or driver bits, 7/8 mm or adjustable wrench for M8 nyloc, thin open-end wrench/needle-nose pliers for small nuts.
- Soldering iron with temperature control + brass heat-set insert tips (M3); wire strippers/crimpers, heat gun, multimeter, clamp meter or inline watt/current meter for stall/load current measurement.
- 3D printer ≥220 × 220 × 250 mm usable bed (design fits 210 × 210 usable; largest XY extent is 188.0 (cradle length; base plates 200.1 square), largest Z is 175.0 (cradle)), PETG/TPU filament, calipers for coupon checks.
- LiPo balance charger, fire-resistant charging bag, non-flammable charging surface, low-voltage alarm, eye protection.
- Optional: torque screwdriver (small), threadlocker, VHB tape, neutral-cure silicone, rubber grommets, cable ties, hook-and-loop straps.

## 5. Budget/design substitutions (must re-run CAD)
- If a different blaster is used, measure it and update `BLASTER_L/H/W`; re-check envelope, trigger access and cradle geometry.
- If a different webcam is used, update `CAMERA_BODY`, camera center and mount interface; re-check height/envelope.
- If a different lazy susan has a different hole pattern, update `TURN_SLOT_ANGLES`/ranges or add matching holes in deck and turntable.
- If the chosen adapter is larger/different, adjust `ADAPTER_ENV`, boss pitch/position; re-run `cad/build.py` and `cad/check_static.py`.
