# ORCAS Software & Hardware Audit (r2 — retry worker)

**Source repo:** `/tmp/opencode/ORCAS` (public ORCAS airsoft/foam turret)
**Target project:** `/root/projects/orcas-foam-turret-cad` (new 12V foam-dart turret CAD)
**Deliverable:** `research/orcas_software_hardware_audit.md`
**Method:** Read every non-firmware file in full; inspected all BMP icons with Pillow; extracted the single-page schematic PDF text with pymupdf. Could NOT render JPG/PNG/PDF visually (this model has no image/PDF input) — image files are treated as UI assets; schematic contents taken from the extracted PDF text layer. Firmware/ was audited by worker r1 (see `orcas_firmware_audit.md`) and is NOT re-audited here.
**Constraint respected:** ORCAS repo NOT modified. No CAD/STL files exist in ORCAS (confirmed via `find -iname '*.stl|*.step|*.stp|*.cad|*.fcstd|*.dxf'` — zero hits). README itself states STL files are NOT shared (sold on Cults3D).

---

## 1. Complete inventory / accounting

### Root-level non-firmware files
| File | What it is | Lines |
|------|-----------|-------|
| `README.md` | Project overview: features, hardware, firmware, software/Raspberry Pi OS, mechanical, tutorial (YouTube links) | 38 |
| `LICENSE` | MIT License, Copyright (c) 2025 yuchung886886 | 21 |
| `Title.jpg` | Project title card (UI asset — not rendered) | — |
| `Demo.jpg` | Feature-demo still (UI asset — not rendered) | — |
| `Tutorial.jpg` | Tutorial playlist thumbnail (UI asset — not rendered) | — |

### Hardware/
| File | What it is |
|------|-----------|
| `Hardware/Schematic_20250903.pdf` | Single-sheet electrical schematic (1 page), extracted via pymupdf |

### Software/ (8 Python files, all read in full)
| File | Lines | Role |
|------|-------|------|
| `Software/orcas_server.py` | 279 | Flask web server, video stream, HTTP control endpoints, serial-bridge coordinator |
| `Software/orcas_serial.py` | 702 | UART framing/protocol to STM32, command/ack definitions, `communicate()` daemon thread |
| `Software/orcas_camera.py` | 29 | PiCamera2 interface (still mode, 2 zoom levels) |
| `Software/orcas_attributes.py` | 64 | Shared `calibration`, `status`, `cmds` dicts; `init()` |
| `Software/orcas_radar.py` | 137 | Ultrasonic "radar" sector processing, proximity warning, radar-chart overlay |
| `Software/orcas_scenarios__calibrating.py` | 174 | Calibration scenario state machine + on-screen angle labels |
| `Software/orcas_scenarios__interacting.py` | 75 | Manual fire scenario (aim icon, on-screen telemetry) |
| `Software/orcas_scenarios__tracking.py` | 271 | Auto target-tracking state machine (HSV + PID + direct fire) |

### Software/static/ — 23 BMP files (UI icons / radar backgrounds; inspected via Pillow)
| File | Size | Mode | Role |
|------|------|------|------|
| `RadarBackground_300.bmp` | 240×240 | P | Radar chart background (max 300) |
| `RadarBackground_600.bmp` | 240×240 | P | Radar chart background (max 600) |
| `RadarBackground_900.bmp` | 240×240 | P | Radar chart background (max 900) |
| `Calibration_disable.bmp` | 50×50 | P | Icon |
| `F1.bmp` | 50×50 | P | Icon (fire trigger) |
| `FireMode_Auto.bmp` | 50×50 | P | Icon |
| `FireMode_Burst.bmp` | 50×50 | P | Icon |
| `FireMode_Safe.bmp` | 50×50 | RGB | Icon |
| `FireMode_Semi.bmp` | 50×50 | P | Icon |
| `Homing.bmp` | 50×50 | P | Icon |
| `Load_disable.bmp` | 50×50 | P | Icon |
| `Load_enable.bmp` | 50×50 | P | Icon |
| `Radar_disable.bmp` | 50×50 | P | Icon |
| `Radar_enable.bmp` | 50×50 | RGB | Icon |
| `Scenario_calibrating.bmp` | 50×50 | P | Icon |
| `Scenario_interacting.bmp` | 50×50 | P | Icon |
| `Scenario_tracking.bmp` | 50×50 | P | Icon |
| `Searchlight_disable.bmp` | 50×50 | P | Icon |
| `Searchlight_enable.bmp` | 50×50 | P | Icon |
| `Unload_disable.bmp` | 50×50 | P | Icon |
| `Unload_enable.bmp` | 50×50 | P | Icon |
| `Zoom_x1.bmp` | 50×50 | P | Icon |
| `Zoom_x2.bmp` | 50×50 | P | Icon |

**Summary:** 3 radar backgrounds (240×240) + 20 control icons (50×50) = **23 BMPs**, all pure UI assets (buttons/overlays), none mechanical.

### Software/templates/
| File | Lines | Role |
|------|-------|------|
| `Software/templates/index.html` | 255 | Client UI: full-screen MJPEG stream + 50×50 image buttons + touch control |

### Confirmed absences
- **Zero CAD/STL/STEP/FreeCAD/DXF files** anywhere in ORCAS. Mechanical parts are proprietary/sold separately (per README §Mechanical components).
- No Raspberry Pi OS image, no BOM, no PCB layout, no enclosure CAD in repo.

---

## 2. Software architecture and key behavior

### orcas_server.py — Flask web server + serial bridge (lines 1–279)
- **Server:** `Flask(__name__)`, runs `host='0.0.0.0', port=5000` (line 279).
- **Threading:** One background daemon thread `orcas_serial.communicate()` started at line 273 (`daemon=True`, polls every 0.2 s, line 701 of `orcas_serial.py`). Flask request handlers run on the main server thread; `generate_frames()` (line 47) is an infinite MJPEG generator loop sleeping `frame_receiving_period` = 0.1 s (orcas_attributes line 25).
- **Serial bridge init:** `orcas_serial.init()` (line 269) opens `/dev/ttyS0 @ 9600 baud 8N1` (orcas_serial.py lines 64–71) and does a `GET_FW_VER` handshake; on failure calls `os._exit(0)` (line 270). Then `orcas_attributes.init()` (line 271), then `orcas_camera.init()` (line 276).

**Endpoints:**
| Route | Method | Behavior (line refs) |
|-------|--------|---------------------|
| `/video_feed` | GET | MJPEG `multipart/x-mixed-replace` stream from `generate_frames()` (91–93) |
| `/update_touch` | POST | Converts touch (x,y,w,h) of displayed frame to `cmds.touch_coor` via `interpolate`; only when scenario != calibrating (95–109) |
| `/clear_touch` | POST | Sets `cmds.clear_coor = 1` (111–114) |
| `/triger_homing` | POST | Sets pan/tilt cmd = negated current angles (return-to-home) (116–120) |
| `/switch_scenario` | POST | Cycles interacting → calibrating → tracking → interacting; re-inits scenario, returns button-img names (122–154) |
| `/switch_fire_mode` | POST | SAFE→SEMI→BURST→AUTO→SAFE (only in interacting); sets enable/disable_safety cmds (156–183) |
| `/toggle_loading` | POST | Toggles `ammo_loading_en`; mutually exclusive with unloading (185–195) |
| `/toggle_unloading` | POST | Toggles `ammo_unloading_en`; mutually exclusive with loading (197–207) |
| `/switch_zoom_level` | POST | Toggles camera zoom 1↔2 via `orcas_camera.switch_cam_zoom_level` (209–216) |
| `/toggle_searchlight` | POST | Sets `enable/disable_searchlight` cmd; PWM duty from `status.searchlight_duty` (218–225) |
| `/toggle_radaar` | POST | (typo "radaar") Sets `enable/disable_radar` cmd; clears/inits radar chart on enable (227–234) |
| `/press_f1` | POST | interacting→`direct_fire=1`; tracking→`toggle_analysis()` (236–242) |
| `/release_f1` | POST | No-op acknowledge (244–246) |
| `/` | GET | Renders `index.html` with initial button images (248–267) |

**Video / aim-icon pipeline** (`generate_frames`, lines 47–88): captures frame → `cv2.rotate(90° clockwise)` → updates `received_frame_size` → if `aim_icon_coor_update_req`, recomputes `get_aim_icon_coor()` (lines 18–45) → crops frame to `displayed_frame_size` (480×640 default) centered on aim icon → applies scenario `attach_info(frame)` → JPEG-encode → yield MJPEG chunk. Aim-icon math uses `camera_fov` (48.8°×62.2°), `parm_B/D/E`, `camera_pan_angle`=2.24°, and `aiming_distance` (ToF) to pan/tilt-project the icon; falls back to frame center when distance/size is 0 (lines 43–45).

### orcas_serial.py — UART framing / protocol / commands (lines 1–702)
- **Framing:** every command = `[0x5A header, cmd_code, params…, checksum=(sum & 0xFF)]`. Every ack = `[0x5A, ack_code, data…, checksum]` (lines 7, 41, 74–77).
- **Port:** `/dev/ttyS0`, 9600 baud, 8N1, timeout 1 s (lines 64–71). Note: Pi Zero 2 W `/dev/ttyS0` is the mini-UART — fixed baud divisors can be a clock-stability risk.
- **Command set (17):** `GET_FW_VER 0x01`, `GET_FIRE_CTRL_STATUS 0x02`, `SET_FIRE_COUNT 0x03`, `SET_FIRE_CTRL_CONFIG 0x04`, `SET_FIRE_SAFETY 0x05`, `SET_AMMO_FEEDER_CONFIG 0x06`, `SET_AMMO_FEEDING 0x07`, `GET_PAN_TILT_STEP_ANGLE 0x08`, `GET_PAN_TILT_CURR_ANGLE 0x09`, `SET_PAN_TILT_ROTATE_ANGLE 0x0A`, `GET_TOF_SENSROS_CTRL_STATUS 0x0B` (typo), `SET_RADAR_EN 0x0C`, `SET_RADAR_CONFIG 0x0D`, `GET_RADAR_RANGING 0x0E`, `GET_AIMING_DISTANCE 0x0F`, `SET_SEARCHLIGHT_PWM 0x10` (lines 8–23).
- **Param lengths** per command (lines 24–39): e.g. `GET_RADAR_RANGING` = 36 bytes (36 sectors), `SET_PAN_TILT_ROTATE_ANGLE` = 4, `SET_AMMO_FEEDING` = 3.
- **Ack codes** (lines 44–55): `0x00 SUCCESS`; `0x01 INVALID_UART_CMD_CODE`; `0x02 INVALID_UART_CMD_CHECKSUM`; `0x10 MMA845X_COMM_FAIL`; `0x11 TILT_MOTOR_STEP_INIT_FAIL`; `0x12 TILT_ENDSTOP_REACHED`; `0x13 PAN_MOTOR_STEP_INIT_FAIL`; `0x20 RADAR_MOTOR_STEP_INIT_FAIL`; `0x21 GY_US42_COMM_FAIL`; `0x22 GY_TOF10M_INIT_FAIL`; `0x23 GY_TOF10M_COMM_FAIL`; `0x30 AEG_PISTON_PULLING_TIMEOUT`.
- **Scaling:** pan/tilt angles ×10 (0.1° resolution), signed 16-bit (`>0x8000` → negative) (lines 307–310, 337–345). Distance/range = raw byte × 4 (lines 528, 499) — units not specified in source. `SET_FIRE_CTRL_CONFIG` duty 0–100, timeout ÷10 (lines 164–173). `SET_AMMO_FEEDER_CONFIG` steps÷10 (line 233). `SET_AMMO_FEEDING` fixed 0x0200 steps, dir 0=load/1=unload (lines 260–269).
- **`communicate()` loop** (lines 572–701): polls current pan/tilt angle + aiming distance each 0.2 s; on touch, converts touch offset to pan/tilt via `interpolate` + `atan(opposite/aiming_distance)` and `set_pan_tilt_rotate_angle`; **firing logic** — touching the aim icon: SAFE or AUTO → `set_fire_count(3)`; SEMI → 1 (if `cease_fire==0`); BURST → 3, then `cease_fire=1`; `direct_fire` (tracking) → SEMI 1 else 3. Also handles safety enable/disable, ammo load/unload, searchlight PWM, radar enable/disable + ranging buffer update.

### orcas_camera.py (lines 1–29)
- `Picamera2()`, uses `sensor_modes[3]`. `init()`: still config `XRGB8888`, 640×480 main, full sensor output size. `switch_cam_zoom_level()`: level 1 → 640×480 (`aim_icon_size=60`); level 2 → 1640×1232 (`aim_icon_size=90`), stops/restarts camera. `capture()` returns raw array. **Pi-specific** (`picamera2`) — not portable to a laptop+USB-webcam host.

### orcas_attributes.py — shared state & calibration (lines 1–64)
- `calibration` (lines 4–9): `camera_fov {width:48.8, height:62.2}`, `parm_B=-14.0`, `parm_D=7.9`, `parm_E=3.7`, `camera_tilt_angle [(39.2,40.6),(-13.8,-10.77)]` (aeg_tilt→camera_tilt pairs), `camera_pan_angle=2.24`.
- `status` (lines 10–31): scenario=`interacting`, fire_mode=`SAFE`, aeg_pan/tilt_angle=0, `aeg_semi_fire_duty=70`, `aeg_auto_fire_duty=100`, `aeg_piston_released_timeout=100`, `feeder_motor_steps_per_shot=210`, aiming_distance=0, ammo loading/unloading flags, searchlight_en/duty=100, camera_zoom_level=1, `frame_receiving_period=0.1`, `displayed_frame_size {480,640}`, `aim_icon_size=60`, `static_icon_size=30`, aim_icon_coor.
- `cmds` (lines 32–46): pan_angle, tilt_angle, touch_coor, touch_holding, clear_coor, direct_fire, cease_fire, safety, load/unload, searchlight, radar.
- `init()` (lines 48–64): chains serial calls — get step angle, set fire ctrl config, set feeder config, searchlight PWM 0, fire safety ON (=SAFE), radar init.

### orcas_radar.py — ultrasonic "radar" (lines 1–137)
- Reads `static/RadarBackground_600.bmp` (line 17); switches background by max distance: >600→900, >300→600, else 300 (lines 52–60). `sectors_count=36` (from 36-byte ranging), `sectors_angle=10°` (line 33). `proximity_warning_threshold=-30` (line 14). `update_radar_chart()` (lines 47–95) computes per-sector range diffs, suppresses small changes, sets `proximity_warning_timeout=10` for warning sectors, draws green/red sector lines around current pan sector. `append_radar_chart()` (lines 118–137) crops radar to a circle and pastes it at bottom-right of frame. `get_proximity_warning_pan_offset()` returns the pan offset to the highest-timeout warning sector (lines 97–116).

### Scenario state machines
**`orcas_scenarios__calibrating.py`** — state machine `horizontal → tilt_up → tilt_down → horizontal`, advanced by touch (`switch_state_request`). `tilt_up_angle=39`, `tilt_down_angle=-14`, `tilt_adjust_period` starts 1.0 s then 0.6 s (lines 7–12). Forces SEMI mode, zoom 2, disables searchlight & radar. `attach_info` draws current tilt angle, center crosshair, and per-row/column camera pan/tilt angle labels using `get_camera_tilt_angle`/`get_camera_pan_angle` (trig calibration using `parm_A`=aiming distance, `parm_B/D/E`, FOV) (lines 71–174).

**`orcas_scenarios__interacting.py`** — manual fire. Draws aim icon (static_icon_size=30 inner square + aim_icon_size=60 outer square), pan/tilt angle text, aiming distance text; appends radar chart if enabled (lines 33–73).

**`orcas_scenarios__tracking.py`** — auto tracker. State machine `standby → tilt_homing → scanning → panning → searching`, plus `analyzing` (toggle via F1). `standby_timeout=5`, `searching_period=0.4`, `searching_timeout=2.0`, `firing_period=1.6` s (lines 7–15). `target_color` HSV: hue 40–90, sat 70–230, val 60–120 (orange dart) (lines 17–22). PID: Kp=[0.6,0.6], Ki=[0.05,0.05], Kd=[0.1,0.1] (lines 24–28). Flow: homing tilts to 0 → enables radar → scanning for proximity warning → pans to warning sector → enables searchlight → searching: HSV mask + contours → PID output converted to `touch_coor` → fires `direct_fire` when target held inside aim icon for `firing_period/searching_period` cycles; loses target for `searching_timeout/searching_period` → back to tilt_homing (SAFE). `analyze_target` reports HSV min/max of center region (lines 86–138).

### UI features in `index.html` (lines 1–255)
- Full-screen `` streaming `/video_feed`, `width:100%`, context-menu and scroll disabled on the image (touchmove preventDefault), touchstart → `/update_touch`, touchend → `/clear_touch` (lines 239–233 JS).
- 50×50 image buttons: Homing, Scenario, Fire Mode, Load, Unload (row 1); Zoom, Searchlight, Radar, F1 (row 2). F1 uses `ontouchstart`/`ontouchend` → `/press_f1`/`/release_f1` (lines 242–252).
- Button images are Jinja template placeholders (`{{ scenario_button_img }}` etc.) populated by `/switch_scenario` JSON; JS swaps `backgroundImage` on response (lines 148–213).
- **Where files are only UI assets:** every BMP in `Software/static/` and the three JPGs are purely visual (icons, radar backgrounds, title/demo/thumbnails). None encode mechanical geometry.

---

## 3. Schematic audit — `Hardware/Schematic_20250903.pdf` (1 page)

Extracted via pymupdf text layer. Single schematic sheet; no PCB layout, no BOM, no part numbers beyond module labels.

### Power tree
- Main input **+12V** (README §Features: "powered by a 12V power supply and an extra airsoft battery").
- **U7 MP1584EN** buck: +12V → **+5V**, labelled "(for MCU & Sensors)".
- **U13 MP1584EN** buck: +12V → **+5V**, labelled "(for Raspberry Pi)".
- **+3.3V** rail present (Pi / MCU IO).
- **U4 Dual_MOSFET_Switch** (×2 instances): PWM-controlled switch, `+VIN/-VIN → +VOUT/-VOUT`, gated by `PWM`; drives `M1 AEG_Motor` and targeting LED.
- Decoupling caps C1/C2/C3 = 0.1 µF; pull-ups R1/R2 = 4.7 kΩ on I2C1; 6.8 Ω resistors present.

### Boards / modules / ICs (designators from schematic text)
| Ref | Module | Function / notes |
|-----|--------|-----------------|
| U1 | STM32F103 (F103R8TX per `.ioc`/startup) | Main MCU; 3.3V/5V/GND; extensive PA/PB/PC/PD GPIO; UART, I2C1/I2C2 |
| U2 | CNC_Shield_V3 | Stepper-driver host (A4988-class, typical for this shield); X/Y/Z step+dir, motor 12V, reset pins |
| U5 / U6 | GY-45 MMA8451 | 3-axis accelerometer/IMU; I2C1 SCL/SDA, INT1/INT2, SA0 |
| U8 | GY-US42 | Ultrasonic "radar" rangefinder; RC/DT/IO/PS |
| U11 | GY_TOF10M | Time-of-flight distance sensor; GPIO2/3/4 |
| U3 | SLIP_RING_12CH | 12-channel slip ring (continuous pan power/signal) |
| U9 | SLIP_RING_6CH | 6-channel slip ring |
| J34 | Raspberry Pi Camera V2 | CSI camera connector |
| — | Raspberry Pi Zero 2 W | GPIO header enumerated (GPIO0–27, UART RX/TX, 3.3V, 5V, GND) |

### Motors
| Ref | Label | Type | Notes |
|-----|-------|------|-------|
| M1 | AEG_Motor | Brushed (airsoft gearbox) | Via U4 MOSFET PWM |
| M2 | Ammo_Feeder | Stepper | 15BY micro stepper per README |
| M3 | Tilt_Motor | Stepper (NEMA17 per README) | Tilt axis |
| M4 | Pan_Motor | Stepper (NEMA17 per README) | Pan axis, +12V, origin endstop S3 |
| M5 | RADAR_Motor | Stepper (15BY micro per README) | Radar rotation, origin endstop S4 |

### Connectors (J1–J35, mostly 2-/4-pin, paired "(to Jx)")
J1↔J6 (pan step/dir), J2↔J14 (+12V), J3↔J10, J4↔J7, J5↔J18 (pan origin S3), J8↔J25, J9↔J13, J11/J12, J15↔J21 (+5V), J16↔J20 (RED_DOT_EN), J17↔J22 (+5V), J19↔J35 (RADAR_MOTOR_SLEEP / FEEDER_MOTOR_SLEEP), J23↔J26 (radar origin S4), J24↔J27 (+5V, I2C1), J28↔J30 (+12V, TARGETING_LED_PWM), J29↔J31 (+12V), J32↔J33 (+5V, I2C1, GY_TOF10M), J34 (Pi Camera), J35 (to J19).

### Sensors & endstops
- S1 AEG_PISTON_ENDSTOP; S3 PAN_MOTOR_ORIGIN; S4 RADAR_MOTOR_ORIGIN.
- IMU (MMA8451), ultrasonic (GY-US42 "radar"), ToF (GY_TOF10M) for aiming distance.

### Voltages summary
+12V main bus; two MP1584EN-derived +5V rails (MCU/sensors, Pi); +3.3V IO. PWM MOSFET switches for the brushed AEG motor and LED.

### Mechanical architecture visible (from README + schematic + image captions; proportions estimated only, no exact dims)
- **Round segmented base** with electronics mounted below the base (service bay beneath the turntable).
- **Pan turntable** driven by M4 NEMA17 stepper, continuous rotation enabled by slip rings (U3 12CH + U9 6CH).
- **Angular / faceted yoke or housing** carrying the tilt axis.
- **Side tilt trunnion** driven by M3 NEMA17 stepper; limit/endstop S3/S4.
- **Front panel** with Raspberry Pi Camera V2 + illumination (searchlight LED board) + red-dot/targeting laser (D1 RED_DOT).
- **Top/right blaster cradle** holding the modified Jinming Gen8 AEG airsoft gearbox (M1) with LED tracer board.
- **Cable routing through slip rings** to allow unlimited pan without cable twisting.
- Power: 12V supply + separate airsoft battery.

---

## 4. Lessons for our new 12V foam-dart turret CAD

Our 26-item list: laptop host; 1080p USB webcam with long cable; ESP32 dev board; serial bus servo adapter ≥12.6V; 2× Feetech STS3215 servos; pan bearing/small turntable; pan-tilt bracket + blaster cradle; tilt pivot bearing; base plate ~32×22cm (must shrink to ≤25×25cm); 3S LiPo; LiPo charger; low-voltage alarm; inline fuse; cutoff switch; 22mm NC e-stop ≥5A; XT60/18AWG/heat-shrink; fasteners; stock motorised foam blaster; PPE; printed target; blaster batteries; darts; camera mount/1–4in screw; USB extension; LiPo bag.

**Explicitly NOT in our list (and ORCAS has them):** Raspberry Pi, STM32, steppers, slip rings, radar/ToF/ultrasonic, multi-motor AEG complexity.

### Adopt from ORCAS
- **Segmented round base with a service bay** — electronics below the turntable, easy access (ORCAS README mechanical; schematic motor/sensor layout). Keeps wiring out of the pan path.
- **Pan → turntable / yoke → tilt separation** — independent pan and tilt axes (ORCAS M4 pan + M3 tilt via CNC shield). Good division for our 2-servo pan-tilt bracket.
- **Cable management & strain relief** — route cables through the pan center/bearing; ORCAS relies on slip rings for continuous pan. Since we omit slip rings, strain relief at the turning interface is critical.
- **Safety chain** — hardware e-stop + software fire SAFE mode + `cease_fire` interlock + `direct_fire` gating (ORCAS orcas_serial.py lines 634–663, orcas_server.py fire-mode endpoints). Map to our 22mm NC e-stop ≥5A + inline fuse + cutoff switch.
- **Manual pan limit because no slip ring** — ORCAS uses slip rings for endless pan; our design has none, so we must add hard mechanical pan stops/stops on the turntable to prevent cable wrap. This is a direct design consequence.

### Avoid / do not copy from ORCAS
- **No Raspberry Pi Zero 2 W** — we use a laptop host + USB webcam; avoids `picamera2`/Pi-specific code (orcas_camera.py) and `/dev/ttyS0` mini-UART clock issues.
- **No STM32** — we use ESP32; avoids the UART serial bridge protocol layer (orcas_serial.py) entirely (ESP32 can speak USB-serial or native USB to the laptop).
- **No steppers / A4988 / CNC shield** — we use 2× STS3215 serial bus servos; avoids stepper tuning, endstops (S1/S3/S4), and the CNC_Shield_V3 complexity.
- **No slip rings** — removes the U3/U9 slip rings and continuous-rotation requirement; trade-off is limited pan range with hard stops.
- **No radar / ToF / ultrasonic** — we do not implement ranging; removes U8 GY-US42, U11 GY_TOF10M, `orcas_radar.py`, and all associated 36-sector processing.
- **No AEG / ammo feeder** — we use a stock motorised foam blaster; removes M1/M2 motors, feeder config, fire-count/duty logic.
- **Do not assume ORCAS proportions** — its base is larger than our ≤25×25 cm constraint (ORCAS base plate concept ~32×22 cm per our list must shrink). Estimate only: ORCAS appears to be a medium desktop turret; ours must be materially smaller.

### Voltage note for our build
ORCAS runs +12V main with MP1584EN to +5V/+3.3V. Our 3S LiPo is 11.1 V nominal / 12.6 V max — the servo adapter must handle ≥12.6 V and the ESP32/5V rail needs regulation; STS3215 servos run on the bus voltage. Include low-voltage alarm (3S cell monitoring), inline fuse, cutoff switch, 22mm NC e-stop ≥5A, XT60/18AWG/heat-shrink, LiPo bag for charging/storage.

---

## 5. Gaps / risks

- **No mechanical CAD in repo** — STLs are proprietary (sold on Cults3D per README). We cannot reuse ORCAS enclosure/turntable/yoke geometry; our CAD must be created from the 26-item list.
- **Single-sheet schematic, no PCB/BOM** — schematic has module labels but no part numbers, values beyond a few resistors/caps, or layout. Power protection beyond the two MP1584ENs is not shown (no fuse/e-stop in schematic — those must be added by us).
- **Software is Pi-locked** — `picamera2`, `/dev/ttyS0`, Raspberry Pi Zero 2 W GPIO; not portable to our laptop+ESP32+USB-webcam architecture. The serial protocol (0x5A framing, 17 commands) would need re-implementation or removal.
- **Serial protocol undocumented outside source** — no spec sheet; command meanings inferred from code only (e.g. distance = byte×4, units unspecified).
- **Firmware not audited here** — STM32 motion/serial bridge (worker r1 covered it); the host↔MCU interface contract is a integration risk if we were reusing it (we are not).
- **Projectile-weapon safety** — fire control (safety, fire count, cease-fire, direct fire) exists in software but no hardware e-stop appears in the schematic; we must hardwire the 22mm NC e-stop and fuse.
- **Slip-ring dependency removed** — ORCAS endless pan needs slip rings; our no-slip-ring design needs hard pan stops and cable strain relief to avoid winding cables.
- **Footprint reduction** — ORCAS base concept (~32×22 cm) must shrink to ≤25×25 cm; pan bearing, turntable, bracket, cradle, and 3S LiPo must fit in the smaller envelope.
- **USB webcam long cable** — signal degradation over a long USB extension; consider active extension or shorter run with the laptop close to the turret.
- **Images not visually verifiable** — Title.jpg/Demo.jpg/Tutorial.jpg and schematic PNG could not be rendered by this model; content taken from README captions and PDF text layer only.

---
*End of audit. File inventory accounting checked; all non-firmware ORCAS files accounted for; zero CAD/STL files present.*
