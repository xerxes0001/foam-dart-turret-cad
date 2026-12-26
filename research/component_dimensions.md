# Camera-Guided Foam Turret — Component Reference Dimensions

> **Historical scope note (added for the auto-fire upgrade):** This research file documents the **pre-auto-fire manual-firing** component basis; statements about manual firing/no trigger actuator below are superseded by the auto-fire upgrade (`docs/AUTOFIRE.md`, `docs/DESIGN.md`, `docs/BOM.md`, `verification_autofire.md`). Component dimensions remain reference background subject to caliper verification.

> **FINAL CAD BASIS (2026-12-26; supersedes earlier placeholder choices in this research note).**
> The implemented design is documented in root `README.md`, `docs/DESIGN.md`, `docs/BOM.md`, `docs/PRINTING.md`, `docs/ASSEMBLY.md`, `docs/SAFETY.md` and the editable CadQuery source in `cad/`.
>
> - **Item 1 host:** laptop / external computer running detection and UI; not enclosed. No CAD envelope.
> - **Item 2 webcam:** final CAD uses a **Logitech C920-class 1080p USB webcam body, 94 (X) × 24 (Y) × 29 (Z) mm**, centred at (0, -5) on the camera platform, lens toward +Y. The C270 in §Item 2 below is retained only as earlier placeholder research and is superseded.
> - **Item 3 ESP32:** Espressif ESP32-DevKitC V4 class; 54.3 mm incl. antenna overhang × 27.94 mm, height allowance 10 mm. Not mechanically bolted (strap/zip-tie slots in base floor); exact purchased board must be checked.
> - **Item 4 serial-bus adapter:** envelope in CAD is the Feetech FE-URT-2 (55.8 × 36.6 × 11.5 mm, 4× Ø3 on 48.8 × 28.8 mm). **Voltage caveat:** FE-URT-2 TTL side is documented 4.8–12 V, not 12.6 V. Confirm the purchased adapter is explicitly rated ≥12.6 V, or use the adapter for bench configuration only and drive the STS3215 bus from the ESP32 with a level shifter/common ground. This list requirement remains an open hardware-verification item.
> - **Item 5–6 servos/horns/cables:** Feetech STS3215 12 V ×2, measured axis frame: tab planes ±15.9 mm; case ±14.4 mm; horn top +18.7 mm (2.8 mm above top tab); centre-screw top +20.2 mm; idler boss to -18.3 mm; connector/plug bottoms about -26.5 mm; supplied horn M3 holes on **PCD14 at 45° diagonals (±4.95, ±4.95) mm**; top M2 hole pairs at 8.3 mm and 29.0 mm from axis, across ±10.25 mm; bottom pairs at 8.3 mm and 32.75 mm, across ±10.25 mm. Verify horn contents and spline index on receipt.
> - **Item 7 pan bearing:** 4-inch round pressed-steel lazy susan, nominal 101.6 mm OD × 56.7 mm ID × 7.94 mm thick; hole pattern varies by maker, so CAD uses 8 radial slots r=32–47 mm and the purchased bearing must be matched/test-fitted.
> - **Item 8 pan-tilt bracket/cradle:** 3D-printed PETG set — `yoke`, `pivot_spacer`, `cradle_frame`, `turntable`, `pan_servo_bracket` plus base parts (see BOM).
> - **Item 9 tilt pivot bearing:** 608ZZ, 8 × 22 × 7 mm, pressed into left yoke cheek (pocket diameter 22.3 mm before coupon test; 1 mm back wall retained, M8 clearance through).
> - **Item 10 base plate:** list's 320 × 220 mm conflicts with the 250 mm limit. Resolved as a **200 × 200 mm rounded-square (R24) base**, printed as separate floor/shell/top deck, raised on four 10 mm feet for under-floor pan cable routing. It fits the 220 × 220 mm printer bed and the 250 × 250 mm envelope.
> - **Item 11 LiPo:** Gens Ace-class 3S 2200 mAh, ≈105 × 33 × 24 mm; printed tray inner 108 × 36 mm, 14 mm walls, bottom at z=14 mm, pack top about z=38 mm; strap down; verify actual pack.
> - **Item 13 alarm:** ≈40 × 26 × 11 mm, Velcro/zip-tie mounted at (72, 15) on base floor.
> - **Item 15 switch:** Bulgin 8600-series DPST rocker, 19.4 × 22 mm cutout, panel recessed to 2.5 mm; verify DC rating of the exact switch.
> - **Item 16 E-stop:** Schneider Harmony XB5AS8442 class, Ø40 mm head, Ø22.5 mm cutout, 82 mm behind panel, 1 NC; CAD reserves the 82 mm depth. **Do not switch motor/servo stall current directly with this contact** unless the purchased contact block is rated for the DC load — use a contactor/relay or rated DC contact block (see `docs/SAFETY.md`).
> - **Item 24 camera mount:** platform has Ø6.6 mm through hole + Ø12.4 × 1.6 mm underside recess at camera centre for a 1/4"-20 screw; verify camera thread/clip and screw protrusion (4.5 mm target for ISO 1222). No separate printed clamp is included yet; check actual camera.
> - **Item 19 blaster:** final reference is **Worker Nightingale 1.0 envelope 220 (Y) × 165 (Z) × 40 (X) mm**, centered on tilt axis Z=180 mm. The pre-auto-fire baseline assumed manual trigger access only; the auto-fire upgrade adds an MG90S + 2 mm Bowden trigger actuator (see `docs/AUTOFIRE.md`). Measure the purchased blaster including trigger/guard, magazine/rails before final printing.

**Project:** orcas-foam-turret-cad  
**Worker:** r3 (CAD research)  
**List:** "Camera-Guided Foam Turret: Component List (12 V version, final list)", 26 items  
**Hard constraint:** overall turret envelope ≤ **300 mm high × 250 mm long × 250 mm wide**  
**Status:** the per-item research below is retained as source-cited background; where it conflicts with the FINAL CAD BASIS above, the final basis and `docs/BOM.md` govern. Exact purchased parts must be re-measured with calipers before freezing final prints.

---

## 1. Constraint note — base plate conflict

List item 10 says "base plate, about 32 x 22 cm". **This conflicts with the 250 mm length limit:** 320 mm > 250 mm.  
**Recommendation:** resize the base footprint to fit within the 250 mm × 250 mm plan, e.g. **240 mm × 210 mm** (leaving ~5 mm clearance each side inside the 250 mm limit), or make it parametric so the footprint shrinks if the chosen blaster is shorter. Height: keep total ≤ 300 mm including camera, pan/tilt stack and blaster.

All dimensions below are in **mm (L × W × H)** unless noted. Mass in grams.

---

## 2. Per-item reference dimensions

### Item 2 — 1080p USB webcam (reference: Logitech C270 HD)

- Reference part: **Logitech C270 HD Webcam (960-001063)** — compact, well-documented. **Note: this is a 720p camera;** a true 1080p model (e.g. C920) is larger and must be re-measured. Treat C270 as a placeholder envelope only.
- Dims incl. fixed mounting clip: **72.91 × 31.91 × 66.64 mm** (W × H × D)  
- Mass: ~75 g  
- Cable: USB-A, 1.5 m (detachable? no — fixed captive cable)  
- Mount: **no 1/4"-20 thread** on the C270; it uses an integrated universal clip (for laptop/monitor). Item 24 covers a 1/4"-20 mount option.
- Source: Logitech C270 datasheet (logitech.com/assets/46735/6/hd-webcam-c270.pdf); Xem Studio envelope page (xemstudio.com/objects/logitech-c270-webcam/)
- Confidence: body dims exact per Logitech; 1080p alternative unknown — **unverified**.

### Item 3 — ESP32 development board (reference: Espressif ESP32-DevKitC V4)

- Reference part: **ESP32-DevKitC V4 (ESP32-WROOM-32E)**, 30-pin, 2 × 19 headers
- PCB: **48.26 × 27.94 mm**, 1.6 mm thick (typical, not published)
- Outline incl. module antenna overhang (WROOM-32E): **≈54.3 mm × 27.94 mm** (antenna overhangs 6.04 mm past one short end, 18.00 mm wide)
- Headers: 2 × 19 pins, **2.54 mm pitch**, rows **25.40 mm apart**; pin centers 1.24/1.30 mm from long edges; first pin 1.29 mm from USB edge
- USB: Micro-USB on short edge opposite antenna; EN and BOOT buttons either side of USB
- Mounting holes: **none** — hold by header pins, edges/cradle, or carrier board
- Height (above/below PCB, not published): WROOM module ≈ 3.1 mm above PCB; USB connector ≈ 3 mm above; header pins hang ≈ 8.5 mm below PCB (with standard headers). **Measure your board.**
- Source: Espressif `esp32_devkitc_v4_dimensions.pdf` (dl.espressif.com); BoxYourCircuit; TeachMeMicro; KapyCAD
- Confidence: outline/header pitch exact per Espressif; heights approximate/unverified.

### Item 4 — Serial bus servo adapter, ≥12.6 V (reference: Feetech FE-URT-2)

- Reference part: **Feetech FE-URT-2 (FE-URT2-C001)** USB-C to TTL/RS485 bus-servo adapter; TTL 3-pin 5264 port matches STS3215
- Dims: **55.8 × 36.6 × 11.5 mm**
- Mounting: four Ø3 mm holes on **48.8 × 28.8 mm** centres
- Mass: 12.5 g
- Interfaces: USB-C host (CH343P), TTL servo port 3-pin 5264 (STS/SCS/HD), RS485 port 4-pin XH, 2.54 mm UART header for MCU, 5.08 mm screw terminal for external servo power
- Power: USB 5 V for configuration; external supply on screw terminal — TTL servos (STS3215 12 V) on G/V1 at **4.8–12 V**; board passes up to 6 A to servo ports
- **Important:** the FE-URT-2 TTL side is specified 4.8–12 V, while a fully charged 3S LiPo is 12.6 V. Use the adapter mainly for bench configuration; in the turret the ESP32 should drive the STS3215 TTL bus directly at battery voltage with a common ground and 3.3 V ↔ 5 V logic-level consideration (ESP32 GPIO is 3.3 V; Feetech bus is single-wire half-duplex TTL — level shifting may be needed depending on the exact board revision).
- Source: Feetech FE-URT-2 page (feetechrc.com/en/530962); FEETECH wiki (ftservo.github.io/ftservo-wiki/en/tools/adapters/); babsco/armdojo/electrolabhi listings
- Confidence: dims consistent across 3+ sources; voltage note borderline — **flag for test**.

### Item 5 — Feetech STS3215 servo, 12 V (reference: ST-3215-C018 / STS3215-C018)

- Reference part: **Feetech ST-3215-C018 (STS3215 series)**, 12 V, 30 kg·cm serial-bus smart servo
- Body size: **45.2 × 24.7 × 35.0 mm** (L × W × H per Feetech product page and spec sheet); **⚠ conflict:** the Switch Science / Akizuki spec-sheet text describes 45.23 (L) × 36.5 (W) × 35 (H), while another Feetech mirror describes 36.5 length × 24.73 width × 35 height. The 45.2 × 24.7 × 35 figure appears on Feetech's own site and LaskaKit; treat the 36.5 width figure as **unverified** until caliper-measured.
- Mass: **55 ± 1 g**
- Mounting ears: 4 holes at corners; mounting-hole centre-to-centre **45.23 mm** along the long axis (one source); hole callout "M3 × 6 machine screw"; another source notes Ø6 relief near holes. **Hole pitch across the short axis not confirmed — measure.**
- Output spline/shaft: **25T, Ø5.9 mm OD**; output shaft Ø6 mm; shaft centre to case edges: 45.23 mm one side, 36.5 mm other side (per one source — conflicts with symmetrical 12.5 mm top/bottom); shaft centre to top/bottom case **12.5 mm each** (per one source)
- Connector/cable: **5264-3P (2.54 mm pitch) 3-pin**, 15 cm wire; pinout: 1 = GND, 2 = Vcc, 3 = Signal/TT (single-wire half-duplex)
- Electrical: operating voltage **4–14 V** (12 V nominal), stall torque **30 kg·cm @ 12 V** (≈ 2.94 N·m), rated torque 10 kg·cm, stall current **2.7 A @ 12 V**, no-load speed 0.222 s/60° @ 12 V, no-load current 180 mA, idle current 30 mA
- Gear ratio 1/345, backlash ≤ 0.5°, rotation unlimited (360° / 4096 steps), case PA+GF, steel gears, ball bearings, 12-bit magnetic encoder
- Horn: plastic POM, 25T spline, horn screw M3 × 6
- Sources: feetech.cn/en/525603; feetechrc.com; feetech spec sheet ST-3215-C018.pdf (2023-7-20) mirrored at laskakit.cz, akizukidenshi.com, pages.switch-science.com; jueruilife.com; laskakit.cz; holocraft.dev
- Confidence: body dims and electrical specs consistent on Feetech's own site; mounting pattern/pitch **needs caliper verification** (sources conflict).

### Item 6 — Servo cables and horns (×2 sets)

- Horn: POM plastic, 25T spline to match STS3215 output; horn screw M3 × 6 (per Feetech spec). Cable: 5264-3P plug on 15 cm pigtail (matches item 5). Source: same as item 5.

### Item 7 — Pan bearing / small turntable

- r4 covers selection. Common reference sizes only (not selected): **100 mm lazy-susan turntable bearing Ø100 × 16 mm H** (aluminum, e.g. smallbearings.com/VXB); miniature ball bearing **608ZZ 8 × 22 × 7 mm** if a small pivot is needed. **Do not design to these without r4's selection.**

### Item 8 — Pan-tilt bracket and blaster cradle

- No standard part (metal/plywood/3D-printed, x1 set). Dimensions derived from items 5, 7, 9, 19 within the 300 × 250 × 250 mm envelope. Design parametrically.

### Item 9 — Tilt pivot bearing (side opposite the servo)

- r4 covers selection. Common reference only: **608ZZ 8 × 22 × 7 mm** deep-groove ball bearing (8 mm bore, 22 mm OD, 7 mm wide, ~12.2 g; sources: bearingsdirect.com, cdybearings.com, precispin.com). **Not selected — confirm with r4.**

### Item 10 — Base plate (~32 × 22 cm → conflicts)

- List value ≈ 320 × 220 mm — **exceeds 250 mm length limit**. Recommend resized footprint **≤ 250 × 250 mm**, e.g. **240 × 210 mm** plate with rubber feet, thickness ~3–6 mm (plywood/aluminium/3D-printed), parametric in CAD. Mounting pattern for servo pan axis and blaster cradle TBD by r4.

### Item 11 — 3S LiPo battery (reference: Gens Ace 2200 mAh 3S 25C, XT60)

- Reference part: **Gens Ace GA-B-25C-2200-3S1P-XT60** (representative; multiple listings vary)
- Dims: approx **105 × 33 × 24 mm** (L × W × H); listings range 103–108 × 33–34.5 × 22–26.5 mm — **±3 mm spread between listings**
- Mass: approx **169–195 g** (listing-dependent; ~170–190 g typical)
- Connector: main **XT60** discharge (14 AWG wire, ~100 mm); balance lead **JST-XH** 3S
- Electrical: 11.1 V nominal (12.6 V fully charged — relevant to items 4/14/15/16), 2200 mAh, 25C cont./50C burst (55 A cont.)
- Typical range up to 3S 5000 mAh is larger (≈ 135–150 mm long) — **do not assume; size bay to the actual pack**
- Recommended battery-bay internal envelope: **≈ 115 × 40 × 30 mm** minimum, plus wire-exit and strain-relief room; make removable and ventilated. LiPo charging only in item 26 bag (external).
- Sources: readymaderc.com (Gens Ace), hobbyking.com (Turnigy Nano-Tech 107 × 34.5 × 26.5 mm, 168–193 g), rcmodelaircraft.com.au (Dualsky 105 × 34.5 × 24 mm), rchobbies.co.nz, powerhobby.com
- Confidence: dims vary by brand — **measure the purchased pack**.

### Item 12 — LiPo balance charger

- External (not enclosed). No turret dims needed. Charge only in fire-resistant bag (item 26).

### Item 13 — Low-voltage battery alarm (1–8S buzzer/LED)

- Reference: generic 1–8S LiPo low-voltage alarm/buzzer (JST-XH balance input)
- Dims: **40 × 29 × 11 mm** (electropeak listing) or **40 × 25 × 11 mm** (flyingtech/wuehlbox/rcdepot listings); mass ~9–14 g
- Mounting: none — typically Velcro'd or zip-tied; connects via balance lead
- Alarm threshold adjustable ~2.7–3.8 V/cell (default ~3.3 V), red LED + buzzer
- Sources: electropeak.com; flyingtech.co.uk; wuehlbox.com; rcdepothobbies.com; szresky.com (BX100: 40 × 27 × 13 mm, 14 g)
- Confidence: dims consistent ~40 × 25–29 × 11 mm across sources; **approximate**.

### Item 14 — Inline fuse holder and fuses (start 5 A)

- Reference: waterproof inline ATO/ATC blade-fuse holder with pigtail wires
- Blade fuse (ATO/ATC standard): **19.1 × 18.5 × 5.1 mm**; choose **5 A** to start (holder fits 1–30/40 A blades)
- Inline holder body: approx **30–44 mm long × 13–16 mm dia** (pigtail style); examples: daierswitches F114-C (12 AWG, 30 cm leads); harfington 18 AWG **30 × 13 × 35 mm**, IP67; octanelighting 12 AWG 5 A holder
- Wire: list item says 18 AWG power wire (item 17); fuse-holder pigtails commonly 12–16 AWG — match to circuit current; 5 A fuse with 18 AWG is acceptable for low-current control circuits, but motor/servo power should be fused at the battery with an appropriately sized fuse (STS3215 stall 2.7 A each × 2 = 5.4 A stall, plus blaster motor — size fuse to blaster/manual; 5 A start per list may nuisance-trip on stall)
- Sources: octanelighting.com; daierswitches.com; harfington.com; nilight.com; amazon listings (Sherco/Apstour/Lumision)
- Confidence: fuse dims exact standard; holder dims vary by brand — **approximate**.

### Item 15 — Power cut-off switch (reference: Bulgin/Arcolectric 8600 series DPST rocker)

- Reference part: **Bulgin (Arcolectric) H8650VBAAL** DPST on-off rocker, panel mount
- Panel cutout: **19.4 × 22 mm** (DP); panel thickness max 3 mm
- Dims: H 21 × W 24 × depth behind panel 12.5 mm (19.9 mm incl. 4.8 × 0.8 mm quick-connect terminals)
- Rating: 10 A @ 250 V AC, **10 A @ 28 V DC** (DC rating — confirm for 12.6 V DC motor load); IP66
- Alternative: KCD1-101 mini rocker 21.0 × 15.0 × 29.5 mm, cutout 19.2 × 13.0 mm, behind-panel depth 24 mm (+10 mm for connectors), listed 12 V 20 A class (SPST though — check pole count)
- List says x1 only: a single DPST switch in the battery + line cuts all turret power; E-stop (item 16) is the separate safety interlock.
- Sources: rsdelivers.com (H8650VBAAL/H8650VBAAK); docs.rs-online.com (R13 round rocker, Ø20.2 mm cutout); sargineer.com (KCD1); e-switch.com (RA8, 19.2 × 13 mm cutout)
- Confidence: Bulgin dims exact per RS datasheet; DC rating at 12.6 V motor load — **verify inrush/stall current vs contact rating**.

### Item 16 — Emergency stop button (reference: Schneider Harmony XB5AS8442)

- Reference part: **Schneider Electric Harmony XB5AS8442** — Ø22 mm panel-mount latching E-stop, red Ø40 mm mushroom head, turn-to-release, 1 NC contact, trigger action
- Head Ø: **40 mm**; mounting hole **Ø22.5 mm** recommended (Ø22.3 +0.4/−0 mm); panel thickness 1–6 mm
- Depth behind panel: **82 mm** (screw-terminal version); front height 43 mm; total installed ≈ 82 mm behind panel — **this is deep; allow budget in the base plate or mount it on an accessible face**
- Contacts: 1 NC slow-break, positive opening per IEC 60947-5-1; Ith 10 A; DC-13: 0.27 A @ 250 V DC (consult Schneider for 12 V DC rating; typically used in control circuits — for directly breaking 12.6 V motor current use a contactor/relay driven by the E-stop NC contact, or a contact block rated for the DC load)
- Cheaper generic alternative: 22 mm latching metal E-stop, Ø32 mm head, 22 mm mount, 5 A @ 12–250 V (vxb.com/belmontwarehouse listings) — shallower, but **confirm contact DC rating**
- Sources: Schneider product data sheets XB5AS8442 / XB4BS8442 (iportal.se.com / media.distrelec.com); vxb.com; belmontwarehouse.com; electrokit.com (LEB22-1/C: Ø36 mm head, Ø22 mm cutout, 50 mm mounting depth, IP65)
- Confidence: Schneider dims exact per datasheet; **DC current rating at 12.6 V needs verification** — E-stop should ideally interrupt the control logic that holds power ON, not directly stall-current of servos/blaster.

### Item 17 — XT60 connectors, 18 AWG wire, heat-shrink

- XT60 male (Amass): **20.5 × 16.0 × 8.1 mm**; female: **21.3 × 16.0 × 8.1 mm**; contact spacing **7.2 mm**; mated pair length ≈ **24 mm** (FingerTech); pin Ø 3.5 mm; rated 30 A (60 A instantaneous per Amass sheet; 35 A with 12 AWG per some retailers)
- 18 AWG wire: conductor Ø **1.02 mm** (0.82 mm²); typical silicone-insulated OD ≈ **2.2–2.6 mm** — **measure the reel**
- Heat-shrink: sized to wire OD + connector barrel (commonly 3–4 mm ID recovered to ~1.5 mm); adhesive-lined recommended for strain relief at the XT60 solder cups
- Sources: Amass XT60 spec PDF (tme.com); hobbydex.com; fingertechrobotics.com; xemstudio.com; fpvbasestore.com
- Confidence: connector dims consistent (~20.5 × 16 × 8.1 mm); wire insulation OD **unverified**.

### Item 18 — Screws, nuts, spacers, straps, zip ties

- No single reference part. Typical CAD sizes: **M3 and M4** socket/button-head screws, nylon standoffs (common 6–20 mm lengths), M3/M4 hex nuts, cable ties 100–200 mm. Heat-set inserts see item notes below.

### Item 19 — Stock foam blaster

- Another worker picks the blaster. **Envelope requirement:** blaster + cradle must fit inside the 250 mm long × 250 mm wide × 300 mm high turret envelope, leaving room for pan/tilt mechanism and camera. Treat blaster envelope as a parametric CAD input (e.g. assume ≤ 220 mm long × 160 mm wide × 120 mm high until a model is chosen) and verify against the actual blaster. Darts/balls: see item 23.

### Item 20 — Eye protection

- External PPE, one per person nearby. No CAD dims.

### Item 21 — Printed target

- External. No CAD dims.

### Item 22 — Batteries for motorised blaster

- Per blaster manual (another worker). If AA cells: 2 × AA ≈ 14.5 × 50 mm each; 18650: Ø18 × 65 mm. **To be confirmed.**

### Item 23 — Spare darts or balls

- External pack. No CAD dims (magazine/hopper sized by blaster choice).

### Item 24 — Camera mount (bracket or 1/4-inch screw)

- Thread: **1/4"-20 UNC** per ISO 1222:2010 (tripod connection). Major Ø **6.350 mm**, pitch **1.27 mm** (20 TPI), pitch Ø 5.525 mm, nut minor Ø 4.975 mm
- Camera-side hole: ≥ **5.5 mm deep**, chamfer ≤ 1 mm; screw protrudes **4.5 ± 0.2 mm** from bearing face; recess around screw ≤ Ø12 mm (1/4" size); optional anti-rotation pin centre **14 mm** from screw axis
- If the webcam lacks a thread (C270 has none — clip only), a 3D-printed bracket clamps the camera body and provides the 1/4"-20 stud, or a 1/4"-20 heat-set insert (Ø8 mm hole, 12.7 mm long insert → min boss Ø19) is embedded in a printed plate
- Sources: ISO 1222:2010 (standards.iteh.ai preview); threadspec.org; kapycad.com/tripod-thread; monoscope-media.com; communitycad.dev
- Confidence: thread dims exact per ISO 1222/ASME B1.1; camera-side min depth 5.5 mm is a common maker reference, not ISO-mandated — **measure the camera**.

### Item 25 — Long flexible USB cable or extension for camera

- No standard part specified. USB-A plug Ø ≈ **6.5–7 mm** OD; cable OD typically **3.5–5 mm**; length as needed (1–2 m typical), flexible/silicone preferred for routing through the pan axis. Strain relief at both ends. **Measure the purchased cable.**

### Item 26 — Fire-resistant LiPo charging bag

- External (charging only, not part of turret envelope). No CAD dims.

---

## 3. Compact reference-dimensions table (mm) for CAD

| # | Item | Reference part (representative) | L | W | H | Mass g | Notes |
|---|------|---------------------------------|---|---|---|--------|-------|
| 2 | Webcam | Logitech C270 (720p placeholder) | 72.91 | 31.91 | 66.64 | ~75 | No 1/4-20; clip mount; 1080p alt bigger |
| 3 | ESP32 | DevKitC V4 (WROOM-32E) | 54.3* | 27.94 | ~10† | — | PCB 48.26 × 27.94; no mounting holes; *incl. 6.04 mm antenna overhang; †height unverified |
| 4 | Servo adapter | Feetech FE-URT-2 | 55.8 | 36.6 | 11.5 | 12.5 | Mount holes 48.8 × 28.8 (Ø3); USB-C |
| 5 | Servo ×2 | Feetech STS3215 12 V | 45.2 | 24.7 | 35.0 | 55 | ⚠ dims conflict: some sources 45.23 × 36.5 × 35; 25T spline Ø5.9; 5264-3P cable |
| 7 | Pan turntable | (r4 selects) | — | — | — | — | e.g. 100 mm lazy susan Ø100 × 16 H (ref only) |
| 9 | Tilt pivot | (r4 selects) | — | — | — | — | e.g. 608ZZ 8 × 22 × 7 (ref only) |
| 10 | Base plate | — | ≤250 | ≤250 | ≤300 (system) | — | List says 320 × 220 → **resize to ≤250 × 250** |
| 11 | 3S LiPo 2200 mAh | Gens Ace (ref) | ~105 | ~33 | ~24 | ~170–195 | XT60 + JST-XH; ±3 mm between listings |
| 13 | LiPo alarm | generic 1–8S | 40 | 25–29 | 11 | 9–14 | JST-XH |
| 14 | Inline fuse holder | ATO/ATC waterproof pigtail | ~30–44 | ~13–16 | ~13–16 | — | Fuse blade 19.1 × 18.5 × 5.1; 5 A start |
| 15 | Power switch | Bulgin 8600 DPST rocker | 24 | 21 | 12.5 | — | Cutout 19.4 × 22; +7.4 mm depth w/ terminals |
| 16 | E-stop | Schneider XB5AS8442 | Ø40 head | — | 82 | — | Cutout Ø22.5; panel 1–6 mm |
| 17 | XT60 pair | Amass XT60-M/F | 20.5–21.3 | 16.0 | 8.1 | ~9.5/pair | Mated ≈ 24 mm; contact spacing 7.2 mm |
| 24 | Camera thread | 1/4"-20 (ISO 1222) | Ø6.350 | — | — | — | Protrusion 4.5 ± 0.2; cam hole ≥ 5.5 deep |

\* ESP32 length incl. antenna overhang (WROOM-32E); PCB alone 48.26 mm.  
† ESP32 height not published by Espressif — estimate; measure.

---

## 4. Recommended CAD clearance allowances

| Feature | Allowance | Rationale |
|---------|-----------|-----------|
| FDM mating parts (slide fit) | +0.3–0.5 mm per face | Typical FDM hole/shaft tolerance |
| Print-in-place gap | ≥ 0.5 mm | Prevents fusion; depends on layer height/line width |
| Screw clearance (M3 screw in hole) | Ø3.4–3.6 mm | M3 major Ø 3.0 mm |
| Heat-set insert hole (finished) | M3: Ø4.0 mm (+0.2–0.3 model allowance if holes print small); M4: Ø5.6–5.7 mm | CNC Kitchen/Ruthex; blind-hole depth = insert length + 1 mm (M3 × 5.7 → ≥ 6.7 mm deep) |
| 1/4"-20 camera hole | Ø6.5–7.0 mm clearance or ISO-1222 thread per maker's tap | Camera thread is loose by design |
| Battery bay (3S 2200 mAh) | ≈ 115 × 40 × 30 mm internal, plus wire exit | ±3 mm pack spread; make removable |
| Servo mounting (STS3215) | Slot holes Ø3.4 mm; confirm 45.23 mm pitch with calipers | Mount pattern not fully confirmed across sources |
| XT60 mating | ≥ 26 mm unmated length clearance; strain-relief loop for wires | 24 mm mated length |
| E-stop behind panel | ≥ 85 mm depth budget | XB5AS8442 is 82 mm behind panel |

---

## 5. Hardware quick notes (items 18/24)

- **Heat-set inserts (M3/M4):** M3 standard 5.7 mm long, insert Ø4.6 mm, hole Ø4.0 mm, min depth 6.7 mm, min wall 1.6 mm; M4 standard 8.1 mm long, insert Ø6.3 mm, hole Ø5.6–5.7 mm, min depth 9.1 mm, min wall 2.1 mm. Short variants exist (M3 × 3.0, M4 × 4.0). Source: CNC Kitchen/3DJake heat-set insert table; Xem Studio; Loftsmith.
- **1/4"-20:** see item 24 above.

---

## 6. Sources

- Feetech STS3215 product page: https://www.feetech.cn/en/525603
- Feetech STS3215 spec sheet (ST-3215-C018, 2023-7-20): https://www.laskakit.cz/user/related_files/feetech-sts3215.pdf (also akizukidenshi.com, pages.switch-science.com)
- Feetech FE-URT-2: https://www.feetechrc.com/en/530962 ; https://ftservo.github.io/ftservo-wiki/en/tools/adapters/
- ESP32-DevKitC V4 dimensions: https://dl.espressif.com/dl/schematics/esp32_devkitc_v4_dimensions.pdf
- Logitech C270 datasheet: https://www.logitech.com/assets/46735/6/hd-webcam-c270.pdf
- XT60 spec (Amass): https://www.tme.com/Document/2d152ced3b7a446066e6c419d84bb460/XT60%20SPEC.pdf ; https://hobbydex.com/rc/specs/connector/xt60/
- 1–8S LiPo alarm: https://electropeak.com/bm18s-1-8s-battery-monitoring ; https://www.flyingtech.co.uk/product/1-8s-lipo-battery-tester-low-voltage-alarm/
- Gens Ace 3S 2200 mAh XT60: https://www.readymaderc.com/products/details/gens-ace-2200mah-3s-lipo-battery ; Turnigy Nano-Tech: https://hobbyking.com/fr_fr/turnigy-nano-tech-2200mah-3s-25c-lipo-pack-wxt60.html
- Inline ATO/ATC fuse holder: https://www.daierswitches.com/products/ato-atc-12awg-inline-standard-blade-fuse-holder ; https://www.harfington.com/en-au/products/p-1317495
- Bulgin 8600 DPST rocker: https://in.rsdelivers.com/product/arcolectric-bulgin-ltd/h8650vbaal/arcolectric-bulgin-ltd-dpst-on-off-on-off-rocker/0319972
- Schneider Harmony E-stop XB5AS8442: https://iportal.se.com/Contents/docs/SQD-XB5AS8442_DATA%20SHEET.PDF
- 1/4"-20 ISO 1222:2010: https://cdn.standards.iteh.ai/samples/55918/c73a7958dcef45ada49bf2fdcc959786/ISO-1222-2010.pdf ; https://threadspec.org/unc/1-4-unc/ ; https://kapycad.com/en/academy/standards/tripod-thread
- Heat-set inserts: https://cnckitchen.com/s/CNCKitchen_Heat-Set-Insert-Dimensions-and-Design-Guidelines.pdf ; https://xemstudio.com/objects/heat-set-inserts/
- 608ZZ bearing: https://www.cdybearings.com/608zz-bearing/ ; https://bearingsdirect.com/608-zz-shielded-ball-bearing-8x22x7-38kdd-mr608zz/
- 100 mm lazy susan: https://smallbearings.com/products/100mm-lazy-susan-aluminum-bearing

---

## 7. Unknowns / to verify before CAD freeze

1. **STS3215 mounting-hole pattern** — short-axis pitch and hole Ø not confirmed across sources; measure with calipers.
2. **ESP32 board height** and exact header-pin protrusion — measure the purchased board.
3. **1080p webcam** — C270 is 720p; choose a 1080p model and measure (C920 ≈ 98 × 68 × 73 mm, unverified).
4. **Actual 3S LiPo pack** — dims vary ±3 mm by brand; size bay to the purchased pack.
5. **E-stop DC rating** at 12.6 V / stall current — likely needs a relay/contactor; do not assume the NC contact breaks motor current directly.
6. **Blaster choice** — item 19 envelope is parametric until another worker selects a blaster.
7. **18 AWG wire OD** — measure the reel.

**Assumption note:** battery (item 11) and blaster (item 19) models are assumptions; all interface dimensions should remain parametric/adjustable in CAD. Overall envelope check: keep pan/tilt stack + blaster + camera within 300 mm H × 250 mm L × 250 mm W.
