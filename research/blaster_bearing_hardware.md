# Blaster, bearing and print-hardware research (worker r4)

> **Historical scope note (added for the auto-fire upgrade):** This research note was written for the **pre-auto-fire manual-firing** baseline; statements below such as "no trigger servo" are historical and are superseded by the auto-fire upgrade documented in `docs/AUTOFIRE.md`, `docs/DESIGN.md`, `docs/BOM.md` and `cad/params.py`. Blaster envelope dimensions/research remain relevant background; verify physical hardware before use.

> **Historical FINAL DESIGN UPDATE — 2026-12-26 (pre-auto-fire; supersedes the older CHOSEN block and the 236 mm/quadrant base concept below).** Current auto-fire CAD supersedes this block where it differs (tilt axis is Z = 173 mm; baseline commit `3f7cdc5` was at Z = 180 mm before repairs).
>
> - **Blaster implemented in CAD:** **Worker Nightingale 1.0** reference envelope **220 mm (Y, length) × 165 mm (Z, height) × 40 mm (X, width)**, centred on tilt axis Z=180 mm (later lowered to Z=173 mm). The Nightingale 2.0 recommendation and its 242 mm height are **not** used: 2.0 plus the camera stack would not fit the 300 mm height limit with margin. Final blaster choice still requires measuring the purchased unit including magazine/rails; trigger must remain accessible. The auto-fire upgrade adds an MG90S + 2 mm Bowden automatic trigger actuator (see `docs/AUTOFIRE.md`).
> - **Base plate resolved:** the list's 32 × 22 cm conflicts with the 250 mm length limit. Final CAD uses a **200 × 200 mm R24 rounded-square base** (base floor + perimeter shell + top deck + four separate 10 mm feet), not a Ø236 mm segmented round base. Every printed part fits a 220 × 220 mm bed; the base floor/shell/deck each fit one piece. The 10 mm feet create an under-floor cable route for the pan servo plugs (bottom at z≈7.4).
> - **Pan bearing:** 4-inch round pressed-steel lazy susan, 101.6 mm OD × 56.7 mm ID × 7.94 mm thick, mounted between top deck z=56–63.94 and turntable z=64–70. Eight radial slots (r=32–47 mm) in deck and turntable accommodate maker-specific hole patterns; confirm the purchased unit.
> - **Tilt pivot:** 608ZZ (8 × 22 × 7 mm) in the left yoke cheek, with printed spacer and M8 pivot bolt/nut; right side is driven directly by the tilt STS3215 through a printed Ø20 coupler boss to the supplied horn.
> - **Servo stack:** both servos use the measured STS3215 axis frame (tab planes ±15.9 mm, horn top +18.7 mm, centre screw +20.2 mm, idler boss -18.3 mm, plugs to about -26.5 mm; horn holes PCD14 at 45° diagonals). See `cad/params.py` and `docs/DESIGN.md` for the implemented stack.
> - **Print material/plan:** PETG structural parts at 220 × 220 mm bed size; see `docs/PRINTING.md` for orientations, supports, and coupon tests. The research sections below remain as source/background and are superseded where they disagree with this block or `docs/`.
>
> **Historical CHOSEN block from initial research (superseded):**

Date: 2026-12-26. Envelope constraint used throughout: overall ≤300 mm H × 250 mm L × 250 mm B, rotating parts inside a Ø250 mm swept footprint (max radius 125 mm from the pan axis). **Historical pre-auto-fire scope:** firing was manual (no trigger actuator in the 26-item list): the cradle had to leave the blaster's own trigger/rev controls physically accessible. This note covers mounting envelope only; the later auto-fire upgrade adds an MG90S/Bowden actuator (see `docs/AUTOFIRE.md`).

CHOSEN: Worker Nightingale 2.0 Semi-Auto flywheel pistol, 239 mm L × 242 mm H (worst case, incl. magazine) × 45 mm W, short/half-length foam darts, XT30 3S 11.1 V 550 mAh LiPo (battery not included) | Pan: 4 in pressed-steel round lazy-susan turntable bearing, 101.6 mm OD × 7.9 mm thick (6 in/152 mm type is the fallback) | Tilt: 608ZZ deep-groove bearing, 8 mm ID × 22 mm OD × 7 mm wide | Print: PETG structural parts; Ø236 mm round base printed as 4 quadrant segments (each ≈118×118 mm) joined with dovetails + M3 heat-set inserts and a central hub disc.

---

## 1. Blaster selection

### 1.1 Headline finding (read this first)

No mainstream big-box motorised blaster (Hasbro Nerf, X-Shot/ZURU, Dart Zone) was found with a manufacturer-stated **body** length ≤220 mm, and most "≤240 mm" numbers in listings collapse into **package/box** dimensions on inspection. Package dimensions are quoted as "product dimensions" by Amazon/retailers for almost every candidate below. The only motorised, currently purchasable blasters with a credible ≤240 mm body length are hobby-channel Worker Nightingale pistols. If big-box retail is mandatory, the Dart Zone Max Venom Pro is the closest option but its length sources conflict (see §1.3) and it must be physically measured before CAD is frozen.

⚠️ **Volt SD-1 and Ace SD-1 are NOT motorised** — see rejected table. Do not use them as motorised-blaster stand-ins.

### 1.2 Primary recommendation — Worker Nightingale 2.0 (Semi-Auto)

| Item | Value | Source / confidence |
|---|---|---|
| Type | Dual-flywheel, motorised (132 flywheel motors), semi-auto, magazine-in-grip pistol | Out of Darts product page; WorkerMod spec table (132 motor, 101 mN·m @3S) — **High** |
| Length × Height × Width | **239 × 242 × 45 mm** | Out of Darts specs ("239mm x 242mm x 45mm"); identical triple at Black Tactical ("45mm x 242mm x 239mm"), BestBlaster ("239*45*242mm", L×W×H), Realistic Gel Blaster UK ("Nightingale dimensions: 23.9 × 4.5 × 24.2 cm") — **Medium-High** for L/W; **Medium** for H meaning (see warning) |
| Weight | 0.58 kg (BestBlaster, Realistic Gel Blaster); 0.7 kg boxed (Worker/JGC listing) | **Medium** |
| Ammunition | Short/half-length foam darts (Stefan); includes 15-round slim angled magazine | Out of Darts (includes 1× 15-rd slim magazine + TPU bumper); Amazon Worker store — **High** |
| Battery | **Not included.** XT30, 3S 11.1 V 550 mAh 80C (WorkerMod table) or 14.8 V/4S variant; Amazon Q&A: "same battery as Nightingale 1.0, XT30, 3S 1100 mAh 25C or above, must not exceed compartment"; compartment 73×30×27 mm (Black Tactical, WorkerMod) | **Medium-High** — buy the specific 550 mAh 11.1 V pack; verify compartment fit |
| Availability (2026 search) | Out of Darts collection page live, from $84.99 USD; Amazon Worker store listings active; multiple EU/UK/AU retailers list it | **Medium-High** |
| Protrusions | No detachable barrel/stock slope overhang beyond the 239 mm body in listings; top/side Picatinny rails included (Out of Darts) — rails sit within the 239×242×45 box presumably; **verify rail ends on receipt** | **Low-Medium** |

Warnings for CAD freeze:

- **Height 242 mm is probably top-of-blaster to bottom-of-inserted-magazine.** The included slim magazine is 221 mm long (Out of Darts mag specs: 221×42.5×18.5 mm) and protrudes well below the grip. Body-only height may be ~165 mm (Nightingale 1.0 figure, §1.4). CAD must use the *with-magazine* envelope until the purchased unit is measured, and the yoke/pan plate must clear the magazine swing when tilting. A shorter magazine should be considered at build time (mounting-envelope decision, not a firing-mechanism change).
- **Length 239 mm leaves only 11 mm total margin** in the Ø250 swept footprint. The pan axis must sit near the blaster's mid-length (≤~119 mm from each end) and the cradle/yoke must not extend beyond the muzzle/rear faces in plan. The tilt pivot (at the grip/CG) will then be offset from the pan axis — acceptable, but it puts a static overturning moment on the pan bearing (§2.1, §4).
- Trigger access: standard trigger + on/off switch on the grip (Frontline Foam Nightingale guide describes two-stage trigger pull on the 1.0). Cradle side plates must stay clear of the grip/trigger zone on the firing side.

### 1.3 Fallback A — Dart Zone Max Venom Pro (mainstream retail, dimensions conflicted)

| Item | Value | Source / confidence |
|---|---|---|
| Type | Brushless-era brushed flywheel, full-auto with semi-auto by trigger pressure, mag-in-grip pistol | Dart Zone official product pages (dartzoneblasters.com/products/venom-pro-uv); CPL Nerf review 2025-08 — **High** |
| Length | **CONFLICTED:** Out of Darts specs list "240mm x 190mm x 150mm" (interpretable as L240) vs Amazon "13 × 2.5 × 10 in" = 330×254 mm, vs Walmart/TikTok "10 × 18.5 × 2.5 in" = 470 mm wide — the latter two are package dimensions with inconsistent axes. CPL Nerf reviewer (measured in hand): "quite short length-wise but fairly tall" | **Low** — do not freeze CAD on OOD's 240 mm |
| Height/width | Unknown; OOD third figure (150 mm) cannot be body width for a pistol — treat OOD triple as unreliable | **Low** |
| Battery | 7.4 V lithium-ion pack **included**, USB charging cable, XT30 lead (CPL review photos/text; Dart Zone: 7.4 V pack, 1000 mAh replacement listed) | **High** |
| Ammunition | Nitroshot+ half-length darts; 2× 12-round magazines, 24 darts included (Dart Zone) | **High** |
| Weight | 422 g (Out of Darts); 2.3 lb packaged (Amazon) | **Low-Medium** |
| Availability | Walmart + Dart Zone direct (US), specialty importers elsewhere (CPL Nerf bought in AU for ~140 AUD) | **High** (US) |

Additional turret-specific problem: the Venom Pro's **rev pad is the back plate of the grip** (squeeze to rev; trigger will not pull until the pad is depressed — CPL Nerf review). A fixed cradle that grips the handle could block or permanently depress it. The cradle must leave the whole grip back and trigger accessible — harder than for the Nightingale. Use only if physically measured ≤240 mm L and the grip-back access is solved in the cradle layout.

### 1.4 Fallback B — Worker Nightingale 1.0 (Semi-Auto / Full-Auto)

| Item | Value | Source / confidence |
|---|---|---|
| Product size | **220 × 165 × 40 mm** (L×H×W) | WorkerMod, Containment Crew, Silver Fox Industries, Wasserspri all list identical "Product Size: 220×165×40mm" — **Medium-High** for body (likely without magazine protrusion — verify) |
| Type | Micro-flywheel pistol, semi-auto or full-auto variants, short darts, slim mag-in-grip | Retailer pages above; Frontline Foam guide — **High** |
| Battery | XT30 LiPo (variant-dependent 2S/3S/4S — Nightingale 2.0 Q&A says 2.0 uses "the same battery as Nightingale 1.0, XT30 3S"); batteries not included for 1.0 at Black Tactical ("Batteries NOT included") | **Medium** — confirm exact pack for the purchased SKU |
| Weight | 450 g package weight (WorkerMod) | **Medium** |
| Availability | Older generation (2.0 released 2024); 1.0 listings persist at specialty retailers but stock is patchy in 2026 search | **Medium-Low** |

Nightingale 1.0 is the better *envelope* fit (L220 gives 30 mm swept margin vs 2.0's 11 mm) if a measured unit confirms L≤220 with magazine fitted and a seller has stock.

### 1.5 Rejected candidates

| Blaster | Motorised? | Why rejected for this envelope | Key sources |
|---|---|---|---|
| **Nerf Elite 2.0 Volt SD-1** | **No** — direct-plunger, single-dart; 2×AAA only powers the integrated light beam (direct-prime-action; "requires two AAA batteries to operate its integrated light") | Not a motorised/flywheel blaster at all. Listing sizes (26.7×20.3×5.7 cm) are package | Nerf Wiki (Fandom) Volt SD-1 page; Hasbro instructions (2×1.5 V AAA); Argos listing |
| **Nerf Elite 2.0 Ace SD-1** | **No** — direct plunger, pull-prime, "No batteries required" | Manual-only micro blaster (13.7×14.3 cm body) | Nerf Wiki Ace SD-1; Amazon.ae/Target AU specs |
| **Nerf Elite 2.0 Phoenix CS-6** | Yes — flywheel, 4×AA (Hasbro instructions; Nerf Wiki) | No credible ≤240 mm body-length source. Retail listings give 39.4–40.6 cm envelope (package-dominated); Target lists 16 in × 12.5 in overall. Detachable stock/barrel are *accessories* (not included), but the body itself is Stryfe-class-or-longer. Rejected without a physical measurement | Hasbro instructions E9961; Amazon.ca/.sg product dimensions; Target |
| **Nerf Elite 2.0 Turbine/Motoblitz, Echo CS-10** | Yes (Turbine/Motoblitz flywheel; Echo spring) | Rifle-class bodies, far over 240 mm; Echo is manual pump-action | Nerf Wiki Elite 2.0 pages |
| **Nerf N-Strike Elite / Modulus Stryfe** | Yes — flywheel, 4×AA, 6-dart clip | **Discontinued** ("Shelf status: Discontinued… only second-hand"; Miraheze wiki) so not "currently/common purchasable" as new stock. Wiki "dimensions" 25.6×42.1 cm are box-size-dominated (Amazon lists same 10.12×16.61 in). Treat body length as unverified ~250 mm class → over budget anyway | Nerf Wiki Miraheze Stryfe page; Amazon Modulus Stryfe listing |
| **Nerf Pro Stryfe X** | Yes — flywheel, removable 11.1 V 1000 mAh LiPo (Hasbro manual F9704), half-length AccuStrike darts | 44.5 cm package envelope (Amazon); no ≤240 mm body source; community reports poor availability after launch | Hasbro instructions F9704; Amazon.fr listing; r/Nerf availability thread |
| **X-Shot Skins Pro Motorized Thrasher** (ZURU, 2025) | Yes — full-auto electric, 1× 7.4 V 14500 800 mAh included (ZURU official) | ZURU official page gives only **package** size 50×6.4×30 cm / 900 g; no body dimensions published; package length implies a body well over 240 mm. Rejected as unverified/oversize | zurutoys.com official product page 36905; Blaster-Time listing |
| **Adventure Force Spectrum** (Walmart exclusive) | Yes — flywheel, 6×AA | Nerf Wiki: 21.5 in / **54.6 cm long fully assembled** (with stock/barrel). Body-only unverified; not ≤240 mm on any usable source | Nerf Wiki Spectrum page; Walmart listing |
| **Nerf Ultra AMP** | Yes — flywheel, 6×AA, Ultra-only darts | 44.5×27.3 cm listing envelope (package); body unverified, Ultra darts are oversize; proprietary ammo | Amazon.ca/.au listings; Blaster-Time; Nerf Wiki AMP |
| **Nerf MicroShots / Jolt-class** | No | Manual spring single-shot pistols | Nerf Wiki MicroShots pages |
| **XTRA Atrox** | Yes — brushless flywheel, 11.1 V 525 mAh modular pack, <37 mm short darts | Promising compact design (582 g, Out of Darts) but **Out of Darts specs literally leave Dimensions blank** and no retailer publishes body length. Cannot be chosen on a guessed number — candidate only after a measured unit is available | Out of Darts Atrox page; XTRA official; AllTheDarts UK listing |

### 1.6 Measurement protocol before CAD freeze (mandatory)

Every blaster number above except Nightingale 1.0/2.0 body size is package-contaminated. On receipt of the chosen unit, measure and record before finalising cradle solids: (1) muzzle-to-rearmost-point length **with loaded magazine fitted**; (2) top-to-lowest (magazine bottom) height; (3) width across slide/rails/safety; (4) distance from tilt-pivot datum (grip screw line) to muzzle and to rear; (5) trigger/rev-control keep-out zones. Budget the CAD cradle to the measured envelope + 2 mm clearance per side, and re-check max radius from pan axis ≤125 mm.

---

## 2. Bearings

### 2.1 Pan bearing (component #7) — 4″ round lazy susan primary, 6″ fallback

**Primary: 4-inch pressed-steel round lazy-susan turntable bearing, nominal 101.6 mm OD × 7.94 mm (5/16″) thick.**

- BEP Ltd (Triangle Mfg pattern): OD 4 in = 101.6 mm, ID 2.23 in = 56.7 mm, thickness 5/16 in = 7.94 mm; Triangle Mfg 4″ series rated 300 lb (136 kg) balanced axial load, #6 screws in 5/32″ (≈4 mm) holes.
- Load check: rotating assembly budget ≤3 kg (≈30 N) is ~4.5× under the 300 lb rating. Overturning moment from a forward CG: worst plausible 2.5 kg at 50 mm offset from pan axis ≈ 1.2 Nm; reacted as a couple across the ~80 mm ball track this is ≈15 N variation on the balls — trivial vs rating. The real risk is not strength but **rocking stiffness/play** of thin pressed plates, which hurts aim repeatability. Mitigations: screw both plates flat to rigid printed faces across all holes, keep rotating CG near the pan axis, and step up to the 6″ bearing if rocking is visible in test.
- Centre hole Ø≈56.7 mm clears cabling/servo horn pass-through.
- Footprint vs envelope: OD 101.6 mm ≪ Ø250 mm swept limit and ≪ Ø236 mm base plate. The bearing itself is not the envelope driver; the rotating top plate (≤Ø236 mm) and blaster (239 mm) are.

**Do not buy by the string "100 mm lazy susan" alone** — listings under that name vary: OD 94.5 mm square variants (GrabCAD 4″ model: actual 94.5 mm side, 8.6 mm thick, with modelled hole pattern), round aluminium types 16 mm thick (VxB: OD 100 mm, height 16 mm — too tall, reject), and steel types 7.9–8.6 mm thick. Specify: *round, pressed/galvanised steel, 4 in nominal, 5/16″ (≈8 mm) thick, both plates pierced*. **Measure the purchased unit (OD, thickness, hole pattern) and parametrise the CAD hole pattern from it** — hole patterns are not standardised across makers. GrabCAD model and Triangle/BEP pages above are reference starting points only.

**Fallback: 6-inch lazy susan** if rocking/moment is unacceptable: 152.4 mm OD × 7.94 mm thick, centre hole ≈119 mm, rated 500 lb (BEP/Rok/Triangle 6″ data); aluminium round 150 mm variant exists (OD 150, ID 79, 10 mm thick, Ø4 holes on 109 mm pitch — lazysusanbearingcn UTOT590-150). Note square 6″ plates have corner sweep radius ≈107 mm and may overhang a round top plate — prefer the round type, or accept and check clearances.

**Rejected as sole pan bearing: 51108 thrust bearing** (40 mm bore × 60 mm OD × 13 mm high; SKF: Cr 25.5 kN, C0 63 kN). It carries axial load only, has no radial or moment capacity, and its two loose washers separate under tilt. It would need a coaxial journal/radial bearing pair to work at all — more parts, more height (13 mm vs 8 mm), no benefit at 3 kg scale.

**Servo drive (within the fixed 26-item list — no belt/pulleys are listed):** mount the pan STS3215 in the base coaxial with the lazy susan, output shaft vertical, horn bolted to a hub on the underside of the rotating plate through the bearing centre hole. The lazy susan carries all radial/axial/moment load; the horn transmits torque only — use slotted bolt holes / oversize clearance so servo shaft radial runout cannot bind against the bearing. Alternative if coaxial binding appears: printed spur gear integral with the rotating plate driven by a gear on the servo horn (printed part, no extra purchased items) — keep the gear mesh zone inside the base housing. Assumption flagged: exact servo-under-bearing stack height must fit the base housing height budget.

### 2.2 Tilt pivot bearing (component #9) — 608ZZ

**Primary: 608ZZ shielded deep-groove ball bearing, 8 mm bore × 22 mm OD × 7 mm wide** (NSK/KOYO data: Cr ≈3.3 kN, C0 ≈1.37 kN). Two-off preferred (one per yoke cheek); minimum one on the non-servo side.

- Load check: tilting mass ≈1.0–1.5 kg; per-side radial load ≤~10 N static — three orders below rating. Size is chosen for availability/price (skateboard-standard, pennies), not strength.
- Fit: press OD into a Ø22.3–22.5 mm printed pocket (0.3–0.5 mm diametral allowance for FDM; verify with a test coupon on the chosen printer/material), bore on an M8 shoulder bolt / Ø8 shaft. 7 mm width fits an 8–10 mm cheek.
- Alignment: tilt-axis datum = servo output axis on one cheek, bearing bore on the other, both located from the same printed cheek datum face. Bore the far cheek bearing pocket and the servo mount pocket from one fixture/CAD datum so the two axes are coaxial within print tolerance; allow the cradle side arm a few tenths of float on the servo horn bolts during assembly, then torque. Do not use the servo's own shaft bearings as the far-side pivot — the 608ZZ exists precisely to carry the far-side load.
- Alternative considered: 6802 (15×24×5 mm, NSK boundary dims; 6802-2RS sealed) — 2 mm thinner with a stiffer Ø15 shaft interface, but less ubiquitous and the Ø8/608 ecosystem (M8 shoulder bolts, flanged variants) is easier to source. Switch only if cheek thickness budget forces a 5 mm bearing. 6808 (40×52×7) is oversize for a tilt cheek and is not recommended here.

---

## 3. Print hardware plan (220×220×250 mm bed)

Bed usable footprint assumed ≈210×210 mm after skirt/brim margin. Any single-piece part must fit that in X/Y (Z headroom 250 mm is generous).

### 3.1 Base plate segmentation

A Ø236 mm round base (within the Ø250 limit) exceeds the bed in both axes (236 > 220). Even two half-discs fail: a half-disc bounding box is 236×118 mm. **Recommended: 4 quadrant segments**, each ≈118×118×6–8 mm, well inside the bed.

- Seams: radial seams along both diagonals, interlocking finger/dovetail tabs (2 per seam) for shear alignment; **2× M3 bolts per seam (8 total)** clamping heat-set inserts (below); assemble on a flat plate/jig, torque progressively.
- Centre weakness: all four quadrants meet at the centre — exactly where the pan bearing mounts. Bridge it with a **separate central hub disc, Ø150–160 mm × 6 mm, printed in one piece** (fits the bed), sandwiched between the quadrant top faces (or under them) and through-bolted to all four quadrants. This also gives the lazy susan a flat, single-piece mounting face. Keep the hub inside Ø236 mm so the base outline stays round.
- Optional stiffener: underside splice battens across each seam (printed strips, M3 into inserts) if quadrant joints show flex under the overturning moment.
- The 100 mm lazy susan (OD 101.6 mm) sits comfortably inside the hub disc; its screw pattern must be measured from the purchased unit (§2.1).

### 3.2 Heat-set inserts, screws, clearances

| Fastener system | Insert (common type) | Printed hole | Blind depth | Min. wall around insert | Clearance hole (screw pass-through, printed) |
|---|---|---|---|---|---|
| M3 | Brass knurled, **OD 4.6 mm × 5.7 mm long** (CNC Kitchen / ruthex RX-M3x5.7 class) | **Ø4.0 mm** (some brands 4.0–4.3 — measure insert OD, use ≈0.85×OD) | ≥6.7 mm (insert L + 1 mm) | ≥1.6 mm (boss Ø ≥9 mm) | Ø3.4 mm ISO normal; **model Ø3.6 mm** for printed shrinkage |
| M4 | ruthex RX-M4x8.1: **OD 6.3 mm × 8.1 mm long** (tip Ø5.5) | **Ø5.6 mm** | ≥9.1 mm (L + 1 mm) | ≥2.1 mm (boss Ø ≥11 mm) | Ø4.5 mm ISO; model Ø4.8 mm printed |

Sources: ruthex RX-M4x8.1 datasheet/retailer spec (OD 6.3, L 8.1, hole 5.6, wall 2.1); CNC Kitchen/ruthex M3 guidance via hole-size charts (OD 4.6, L 5.7, hole 4.0, depth ≥6.7, wall ≥1.6). **Measure every insert batch with calipers before printing bosses** — clone inserts vary ±0.3 mm.

Suggested screw schedule (socket-head, assumption-flagged where noted):

- Base quadrant seams: M3×16 into M3 inserts (8×).
- Lazy-susan plates to printed hub/top plate: M4×12 into M4 inserts *or* through-bolts with nuts (bearing holes ≈Ø4–5 mm for #6 screws; M4 clearance 4.8 mm printed, ream to fit measured holes).
- Servo mounts (STS3215 flange holes): M3×8/M3×12 into M3 inserts — *assumption: flange holes accept M3; verify against the servo drawing (45.2×24.7×35 mm body) before printing.*
- Yoke cheek-to-base and cradle joints: M3×12/16 into inserts; gusset roots get a fastener pair where the load path is bending-critical.
- Print a **fastener test coupon** (M3/M4 insert holes + clearance holes + 608ZZ pocket) on the actual printer/material first; adjust hole diameters by measured shrinkage.

### 3.3 Material and print settings (structural FDM)

- **PETG recommended for all structural parts** (base quadrants, hub, cheeks/yoke, cradle): tougher and more impact/creep tolerant than PLA, softens ≈80 °C vs PLA ≈60 °C, heat-set inserts seat reliably. PLA+ is acceptable for fit-prototypes only (stiff but brittle; avoid near motors/sun/hot car). ABS/ASA only with an enclosed, vented printer (ASA ≈110 °C class; fumes and warp risk).
- Walls/perimeters: **4 perimeters (≈1.6–2.0 mm)** on load parts — strength lives in walls, not infill. Infill 40–60% gyroid for cheeks, hub and cradle arms; 20–30% for covers/non-structural shells. Solid-ish top/bottom (≥5 layers) on mounting faces.
- Orientation: print cheeks so bending loads run **along** layers, not across them (layer adhesion is the weak direction); base quadrants flat (load mostly in-plane + insert pull-out — keep inserts ≥1.6 mm from edges). Add ≥2 mm fillets at every gusset/cheek root; avoid sharp internal corners at insert bosses.
- All heat-set inserts: install with a temperature-controlled tip (≈200–220 °C class for PETG per insert vendor guidance), straight, in one press — cocked inserts are the most common failure in printed assemblies.

---

## 4. Yoke/gusset rough sizing for STS3215 tilt + pan (brief)

Servo reference: Feetech STS3215 body **45.2 × 35 × 24.7 mm**, 55 g; torque class 30 kg·cm stall / **10 kg·cm rated @12 V** (19.5 kg·cm stall @7.4 V C001 variant). Design to the *rated* figure, not stall.

- **Tilt torque budget (governing):** torque = tilting mass × g × CG offset from tilt axis. At 1.5 kg tilting mass (blaster 0.58 kg + magazine/darts + cradle + camera share), offset must be ≤45 mm to stay under ≈6.8 kg·cm rated (1.5×9.81×0.045 = 0.66 Nm). At 100 mm offset the same mass needs 15 kg·cm — over rated torque. **Layout rule: put the tilt axis within ~30–45 mm of the combined blaster+camera CG** (typically near the grip/magazine top area for Nightingale-class pistols), and/or add a small counterweight tail on the cradle. Camera mounted above the blaster raises CG and adds offset when tilted — include its mass in the tilting budget.
- **Pan torque:** dominated by bearing friction and inertia, not gravity (if CG kept near pan axis). Lazy-susan friction torque at 30 N axial is negligible (≪1 kg·cm); direct coaxial horn drive is adequate. Keep forward CG offset from pan axis ≤~60 mm to limit overturning on the pan bearing (§2.1).
- **Cheeks/yoke:** ≥6 mm thick (4 PETG walls + infill) at the bearing/servo pockets, tapering to ≥4 mm away from the pivot; triangular gussets at (a) cheek-to-rotating-plate roots on both sides and (b) around the tilt-servo mount, gusset thickness 3–5 mm, root fillets ≥2 mm. Servo mount plate ≥4 mm with M3 inserts at all flange holes; servo body pocket must clear 45.2×35 mm plus cable bend radius.
- **Pivot height:** pivot axis ≥100 mm above the rotating plate surface so the inserted magazine (bottom ≈140 mm below pivot for Nightingale 2.0 worst case, §1.2) clears the plate/base through the tilt range — verify by swept-volume check in CAD at min/max tilt; if it fails, raise the pivot or shorten the magazine, do not notch the base ad hoc.
- **Cheek spacing:** inner faces clear blaster width (45 mm) + cradle arms + 2 mm/side; bearing pockets (Ø22.3–22.5) coaxial per §2.2. All cheek/plate joints: M3 inserts, boss Ø≥9 mm around each insert.

---

## 5. Sources

Accessed 2026-12-26. Confidence definitions: High = manufacturer or ≥2 independent agreeing sources; Medium = one reputable retailer/review or consistent secondary data; Low = single/conflicted listing (package-size contamination suspected).

**Blaster — chosen/fallbacks**
- Worker Nightingale 2.0: Out of Darts product page (239×242×45 mm, $84.99, includes 15-rd slim mag) — https://outofdarts.com/products/worker-nightingale-2-blaster ; Black Tactical (45×242×239 mm, compartment 73×30×27, batteries not included) — https://black-tactical.com/products/worker---nightingale-2-foam-blaster ; BestBlaster UK (239*45*242, 0.58 kg) — https://bestblaster.co.uk/products/worker-nightingale-2-0-dual-flywheel-nerf-gun ; WorkerMod spec table (132 motor, 3S 550 mAh) — https://workermod.com/product/worker-mod-nightingale-2-0-blaster-short-foam-dart-toy ; Amazon Worker store Q&A (XT30 3S) — https://amazon.com/stores/WORKER/page/C9D47C95-4FB9-4E6E-B4B6-4CACD19A3ADE
- Worker Nightingale 1.0: WorkerMod / Containment Crew / Silver Fox Industries (220×165×40 mm product size) — https://workermod.com/product/worker-mod-full-auto-nightingale-motorized-blaster-color-blue-orange ; https://containmentcrew.com/shop/brand/wkr/wk-fly/w0659p ; Frontline Foam Nightingale guide (trigger/battery) — https://frontlinefoam.com/info-about-your-worker-nightingale
- Dart Zone Venom Pro: Dart Zone official (7.4 V pack included, half-length darts) — https://dartzoneblasters.com/products/venom-pro-uv ; Out of Darts specs (240×190×150 mm, 422 g — conflicted, see §1.3) — https://outofdarts.com/products/dart-zone-max-venom-pro-flywheel-blaster ; CPL Nerf review 2025-08 (rev-pad grip back, XT30, short-length/tall) — http://cplnerf.blogspot.com/2025/08/review-dart-zone-venom-pro.html ; Amazon listing (13×2.5×10 in — package) — https://amazon.com/Nitroshot-Half-Length-Full-Auto-Motorized-Blaster/dp/B09CY4LXR8

**Blaster — rejected**
- Volt SD-1 (direct plunger, AAA for light only): https://nerf.fandom.com/wiki/Volt_SD-1 ; Hasbro instructions — https://instructions.hasbro.com/en-au/instruction/nerf-elite-2-0-volt-sd-1-blaster-6-official-nerf-darts-light-beam-targeting-2-dart-storage-2-tactical-rails
- Ace SD-1 (manual, no batteries): https://nerf.fandom.com/wiki/Ace_SD-1
- Phoenix CS-6 (flywheel 4×AA; 39.4–40.6 cm listing envelope): https://nerf.fandom.com/wiki/Phoenix_CS-6 ; Hasbro instructions E9961 — https://instructions.hasbro.com/en-us/instruction/nerf-elite-2-0-phoenix-cs-6-motorized-blaster-12-official-nerf-darts-scope-clip-built-in-customizing-capabilities ; Target (16×12.5 in overall) — https://target.com/p/nerf-elite-2-0-star-phoenix-cs-6-blaster/-/A-79391385
- Stryfe (discontinued; 4×AA flywheel): https://nerf.miraheze.org/wiki/Stryfe_(N-Strike_Elite)
- Stryfe X (11.1 V 1000 mAh LiPo; 44.5 cm package): Hasbro instructions F9704 — https://instructions.hasbro.com/en-us/instruction/nerf-pro-stryfe-x-dart-blaster-battery-30-nerf-accustrike-half-length-darts-magazine-eyewear
- X-Shot Thrasher (ZURU official: package 50×6.4×30 cm only): https://zurutoys.com/en-US/products/xshot-skins-pro-series-motorised-thrasher-30-darts-36905
- Spectrum (54.6 cm fully assembled): https://nerf.fandom.com/wiki/Spectrum
- Ultra AMP (44.5 cm envelope, 6×AA): https://nerf.fandom.com/wiki/AMP ; Amazon.ca listing
- XTRA Atrox (dimensions blank at Out of Darts): https://outofdarts.com/products/xtra-atrox-brushless-flywheel-blaster

**Bearings**
- 4″ lazy susan (OD 101.6, ID 56.7, T 7.94, 300 lb): https://bepltd.com/products/lazy-susan-bearing-4-or-100mm-swivel-turntable-bearing-heavy-duty ; Triangle Mfg 4″ page — https://triangleoshkosh.com/lazy-susan-turntable-bearing-4-inch ; GrabCAD 4″ model (94.5 mm variant warning) — https://grabcad.com/library/4-inch-lazy-susan-turntable-steel-ball-bearing-rotating-tray-table-1
- 6″ lazy susan (152.4 OD, 7.94 T, 500 lb): https://bepltd.com/products/lazy-susan-bearing-6-or-150mm-swivel-turntable-bearing-heavy-duty-2 ; aluminium 150 mm data — https://lazysusanbearingcn.com/product/150mm6-standard-low-profile-small-aluminum-lazy-susan-turntable-bearing-utot590-15010mm6
- 51108 thrust (40×60×13, Cr 25.5 kN / C0 63 kN): SKF product page — https://www.skf.com/my/products/rolling-bearings/ball-bearings/thrust-ball-bearings/productid-51108
- 608ZZ (8×22×7, Cr 3.3 kN / C0 1.37 kN): NSK/KOYO datasheet via bearingscope — https://bearingscope.com/bearing-sizes/model/608ZZ
- 6802 (15×24×5): NSK boundary dimensions — https://nsk.com/engineering/6802-dgbb-sr.html

**Print hardware / servo**
- M3 heat-set insert (OD 4.6 × L 5.7, hole Ø4.0, depth ≥6.7, wall ≥1.6): CNC Kitchen/ruthex guidance via https://machinistcentral.com/tools/heat-set-insert-hole-size.html and https://buildcad.ai/guides/3d-print-hole-sizes
- M4 heat-set insert ruthex RX-M4x8.1 (OD 6.3 × L 8.1, hole Ø5.6, depth ≥9.1, wall ≥2.1): https://www.ruthex.de/en/products/ruthex-gewindeeinsatz-m4-50-stuck-rx-m4x8-1-messing-gewindebuchsen ; https://xemstudio.com/objects/heat-set-inserts-ruthex/insert-rx-m4x8_1
- Printed clearance holes (M3 Ø3.6 modelled, M4 Ø4.8 modelled): https://buildcad.ai/guides/3d-print-hole-sizes ; https://www.partwork.ai/blog/bolt-hole-size-chart-3d-printing/
- PETG vs PLA/ASA (heat 60/80/110 °C class, toughness): CNC Kitchen — https://www.cnckitchen.com/blog/comparing-pla-petg-amp-asa-feat-prusament
- STS3215 (45.2×24.7×35 mm, 30 kg·cm stall / 10 kg·cm rated @12 V): Robotopian/Feetech listings — https://robotopian.com/collections/feetech/products/feetech-sts3215-servo ; https://feetechrc.com/2020-05-13_56655.html

## 6. Open risks / assumptions log

1. Nightingale 2.0 height (242 mm) measurement basis (with/without magazine) unverified — worst-case used; measure on receipt (§1.6).
2. Nightingale 2.0 length 239 mm leaves 11 mm swept margin — pan-axis placement and cradle plan extent are critical; if measured length with fitted rails/magazine exceeds 240 mm, pivot-to-Nightingale-1.0 fallback decision (§1.4).
3. Venom Pro dimensions conflicted (§1.3) — do not CAD to OOD's 240 mm figure.
4. Lazy-susan hole patterns vary by maker — purchased unit must be measured; CAD pattern parametrised (§2.1).
5. STS3215 flange hole size assumed M3-clearance-compatible — verify against servo drawing.
6. 608ZZ printed pocket allowance (Ø22.3–22.5 mm) is printer/material-dependent — coupon test required (§3.2).
7. All torque figures use rated (10 kg·cm @12 V) not stall torque; tilting-mass budget 1.5 kg assumed — recheck with r3 component masses when available.
