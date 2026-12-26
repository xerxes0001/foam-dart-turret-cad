"""Shared dimensions (mm) for the ORCAS-inspired 12 V foam-dart turret.

Coordinate system: +X = right, +Y = forward (muzzle), +Z = up, origin on
the floor under the pan axis.  Printable-part functions return CadQuery
Workplane geometry in this assembly frame.

Servo stack values are taken from the measured Feetech STS3215 axis-frame
(neka-nat/fable-feetech-arm) and the official drawing:
  tab planes +/-15.9 from axis centre; horn top face +18.7, centre-screw
  top +20.2; idler boss -18.3; connector plug bottoms about -26.5.
These supersede the older simplified 32+3 mm assumption.
"""
from math import sqrt

# ---------------- envelope / reference assemblies ----------------
ENV_H, ENV_L, ENV_B = 300.0, 250.0, 250.0

# Worker Nightingale 1.0 reference blaster envelope (220 x 165 x 40 mm)
BLASTER_L, BLASTER_H, BLASTER_W = 220.0, 165.0, 40.0
TILT_AXIS_Z = 173.0  # lowered 7 mm to make room for 6 mm blaster-top/camera-platform gap
BLASTER_Y0, BLASTER_Y1 = -BLASTER_L / 2, BLASTER_L / 2          # -110 .. +110
BLASTER_Z0, BLASTER_Z1 = TILT_AXIS_Z - BLASTER_H / 2, TILT_AXIS_Z + BLASTER_H / 2  # 90.5 .. 255.5
BLASTER_X0, BLASTER_X1 = -BLASTER_W / 2, BLASTER_W / 2          # -20 .. +20

# ---------------- base ----------------
# 10 mm feet give clear under-floor routing for the pan-servo plugs.
FOOT_H = 10.0
FOOT_D, FOOT_XY = 22.0, 84.0
BASE_W = 200.0
BASE_R = 24.0
WALL_T = 4.0
BOTTOM_Z0, BOTTOM_Z1 = FOOT_H, FOOT_H + 4.0        # 10 .. 14
SHELL_Z0, SHELL_Z1 = BOTTOM_Z1, 52.0               # 14 .. 52
DECK_Z0, DECK_Z1 = 52.0, 56.0                      # 52 .. 56
DECK_HOLE_D = 56.0
DECK_CORNER_HOLES = [(-88, -88), (88, -88), (88, 88), (-88, 88)]
DECK_CABLE_HOLE = (90.0, -50.0, 10.0)              # x, y, d; r=103 clear of turntable, off ESP32
# Rear panel features (wall outer plane y=-100, wall 4 mm thick)
ESTOP_X, ESTOP_Z, ESTOP_CUT_D = -40.0, 34.0, 22.5
SWITCH_X, SWITCH_Z = 40.0, 34.0
SWITCH_CUT_W, SWITCH_CUT_H = 19.4, 22.0
USB_HOLE = (100.0, -60.0, 30.0, 12.0)              # on +X wall: x wall, y, z, dia
SHELL_BOSS_XY = [(-88, -88), (88, -88), (88, 88), (-88, 88)]
SHELL_BOSS_D = 10.0

# ---------------- pan bearing / turntable ----------------
BEARING_OD = 101.6
BEARING_ID = 56.7
BEARING_T = 7.94
BEARING_Z0 = DECK_Z1                               # 56
BEARING_Z1 = BEARING_Z0 + BEARING_T                # 63.94
TURN_Z0 = 64.0
TURN_Z1 = 70.0
TURN_D = 176.0
TURN_HUB_D = 44.0
TURN_SLOT_ANGLES = [i * 45.0 for i in range(8)]
TURN_SLOT_R0, TURN_SLOT_R1, TURN_SLOT_W = 32.0, 47.0, 4.6
TURN_HORN_COUNTERBORE_D = 6.2
TURN_HORN_COUNTERBORE_DEPTH = 13.4                 # M3x6 socket head, 4.0 mm clamp
TURN_NUT_ACROSS_FLATS = 5.8                        # hex pocket for M3 nut under turntable (yoke bolts)
TURN_NUT_POCKET_DEPTH = 2.5
TURN_CENTER_RECESS_DEPTH = 2.5                     # centre-screw clearance (old 1.7 gave 0.2 mm)

# ---------------- Feetech STS3215 measured geometry ----------------
SERVO_L, SERVO_W = 45.23, 24.73
SERVO_TAB_OFFSET = 15.9                            # axis to tab plane
SERVO_CASE_HALF = 14.4                             # axis to case face
SERVO_SHAFT_FROM_END = 10.11                       # output end to axis
SERVO_TOP_SHAFT_OFFSET = 8.3                       # top M2 pair nearest axis
SERVO_BOTTOM_NEAR_OFFSET = 8.3
SERVO_TOP_HOLE_DX, SERVO_TOP_HOLE_DY = 20.7, 20.5
SERVO_BOTTOM_HOLE_DX, SERVO_BOTTOM_HOLE_DY = 24.45, 20.5
SERVO_HORN_TOP_FROM_BOTTOM_TAB = 34.6              # +18.7 - (-15.9)
SERVO_HORN_TOP_FROM_TOP_TAB = 2.8                  # +18.7 - 15.9
SERVO_HORN_CENTER_SCREW_FROM_BOTTOM_TAB = 36.1     # +20.2 + 15.9
SERVO_HORN_SCREW_PROTRUDE = 1.5                    # +20.2 - +18.7
SERVO_IDLER_BOSS_BELOW_BOTTOM_TAB = 2.4            # -18.3 -> -15.9
SERVO_PLUG_BELOW_BOTTOM_TAB = 10.6                 # -26.5 -> -15.9
SERVO_CONNECTOR_BAY_BELOW_BOTTOM_TAB = 1.8         # -17.7 -> -15.9

HORN_D, HORN_PCD = 19.95, 14.0
HORN_HOLE_MAG = 4.95                               # (+/-4.95, +/-4.95) = PCD14
HORN_HOLES_UV = [(-HORN_HOLE_MAG, -HORN_HOLE_MAG), (-HORN_HOLE_MAG, HORN_HOLE_MAG),
                 (HORN_HOLE_MAG, -HORN_HOLE_MAG), (HORN_HOLE_MAG, HORN_HOLE_MAG)]
HORN_CENTER_SCREW_D = 5.5

# Pan servo: bottom tab plane z=18 sits on the pan bracket; output axis (0,0).
PAN_BRACKET_Z0, PAN_BRACKET_Z1 = BOTTOM_Z1, BOTTOM_Z1 + 4.0  # 14 .. 18
PAN_BOTTOM_TAB_Z = PAN_BRACKET_Z1                              # 18
PAN_SERVO_AXIS_Z = PAN_BOTTOM_TAB_Z + SERVO_TAB_OFFSET         # 33.9
PAN_SERVO_Z0 = PAN_BOTTOM_TAB_Z + SERVO_TAB_OFFSET - SERVO_CASE_HALF   # 19.5
PAN_SERVO_TOP_Z = PAN_BOTTOM_TAB_Z + SERVO_TAB_OFFSET + SERVO_CASE_HALF  # 48.3
PAN_IDLER_BOTTOM_Z = PAN_BOTTOM_TAB_Z - SERVO_IDLER_BOSS_BELOW_BOTTOM_TAB  # 15.6
PAN_PLUG_BOTTOM_Z = PAN_BOTTOM_TAB_Z - SERVO_PLUG_BELOW_BOTTOM_TAB          # 7.4
PAN_HORN_TOP_Z = PAN_BOTTOM_TAB_Z + SERVO_HORN_TOP_FROM_BOTTOM_TAB         # 52.6
PAN_HORN_BOTTOM_Z = PAN_HORN_TOP_Z - SERVO_HORN_TOP_FROM_TOP_TAB           # 49.8
PAN_HORN_CENTER_SCREW_TOP_Z = PAN_BOTTOM_TAB_Z + SERVO_HORN_CENTER_SCREW_FROM_BOTTOM_TAB  # 54.1
PAN_SERVO_XMIN = -SERVO_SHAFT_FROM_END              # -10.11
PAN_SERVO_XMAX = SERVO_L - SERVO_SHAFT_FROM_END     # +35.12
PAN_SERVO_Y = SERVO_W / 2                           # 12.365
PAN_BRACKET_X0, PAN_BRACKET_X1 = -14.0, 39.0
PAN_BRACKET_Y0, PAN_BRACKET_Y1 = -24.0, 24.0
PAN_BRACKET_M3 = [(-8.0, -19.0), (-8.0, 19.0), (34.0, -19.0), (34.0, 19.0)]
PAN_BOTTOM_HOLES = [
    (SERVO_BOTTOM_NEAR_OFFSET, -SERVO_BOTTOM_HOLE_DY / 2),
    (SERVO_BOTTOM_NEAR_OFFSET, SERVO_BOTTOM_HOLE_DY / 2),
    (SERVO_BOTTOM_NEAR_OFFSET + SERVO_BOTTOM_HOLE_DX, -SERVO_BOTTOM_HOLE_DY / 2),
    (SERVO_BOTTOM_NEAR_OFFSET + SERVO_BOTTOM_HOLE_DX, SERVO_BOTTOM_HOLE_DY / 2),
]
# connector bay / plug region mapped to global X (our X is mirrored vs fable axis frame)
PAN_PLUG_X0, PAN_PLUG_X1 = 11.0, 17.0
PAN_CONNECTOR_X0, PAN_CONNECTOR_X1 = 16.6, 29.9
PAN_CONNECTOR_HALF_Y = 9.2
PAN_PLUG_HALF_Y = 9.5
TURN_HUB_BOTTOM_Z = PAN_HORN_TOP_Z                  # 52.6
TURN_HUB_H = TURN_Z0 - TURN_HUB_BOTTOM_Z            # 11.4

# ---------------- tilt yoke / cradle ----------------
CRADLE_INNER_X = 20.4
CRADLE_LEFT_X0, CRADLE_LEFT_X1 = -25.4, -20.4       # 5 mm
CRADLE_RIGHT_X0, CRADLE_RIGHT_X1 = 20.4, 23.9       # 3.5 mm
YOKE_LEFT_INNER_X = -30.0
YOKE_LEFT_OUTER_X = -38.0
LEFT_BEARING_POCKET_D = 22.3                       # 608ZZ press fit with FDM allowance (coupon-test)
LEFT_BEARING_POCKET_DEPTH = 7.0
PIVOT_LEFT_X0 = -26.0                              # left arm thickened to 5.6 mm for M8 countersink
LEFT_SPACER_X0, LEFT_SPACER_X1 = -30.0, PIVOT_LEFT_X0  # 4.0 mm printed spacer
YOKE_RIGHT_INNER_X = 25.4
YOKE_RIGHT_OUTER_X = 31.4                          # 6 mm thick
RIGHT_CHEEK_HOLE_D = 21.0                          # clears horn + coupler boss (r10)
TILT_SERVO_TOP_TAB_X = YOKE_RIGHT_OUTER_X          # servo top tabs seat here
TILT_AXIS_X = TILT_SERVO_TOP_TAB_X + SERVO_TAB_OFFSET   # 47.3
TILT_SERVO_CASE_X0 = TILT_AXIS_X - SERVO_CASE_HALF      # 32.9
TILT_SERVO_CASE_X1 = TILT_AXIS_X + SERVO_CASE_HALF      # 61.7
TILT_SERVO_BOTTOM_TAB_X = TILT_AXIS_X + SERVO_TAB_OFFSET        # 63.2
TILT_SERVO_IDLER_END_X = TILT_AXIS_X + 18.3                     # 65.6
TILT_SERVO_PLUG_END_X = TILT_AXIS_X + 26.5                      # 73.8
TILT_HORN_BACK_X = TILT_SERVO_TOP_TAB_X                         # 31.4
TILT_HORN_FACE_X = TILT_HORN_BACK_X - SERVO_HORN_TOP_FROM_TOP_TAB  # 28.6
TILT_HORN_SCREW_TOP_X = TILT_HORN_BACK_X - 4.3                  # 27.1
TILT_HORN_SCREW_BOTTOM_X = TILT_HORN_FACE_X                     # 28.6
CRADLE_HORN_BOSS_R = 10.0
CRADLE_HORN_BOSS_X1 = TILT_HORN_FACE_X                          # 28.6
CRADLE_HORN_CENTER_HOLE_D = 6.5
CRADLE_HORN_CBORE_D = 6.0
CRADLE_HORN_CBORE_DEPTH = 1.3  # 90 deg seat for ISO10642 M3 head dia 6
TILT_SERVO_M2_YZ = [(sy * SERVO_TOP_HOLE_DY / 2,
                     TILT_AXIS_Z + SERVO_TOP_SHAFT_OFFSET + i * SERVO_TOP_HOLE_DX)
                    for sy in (-1, 1) for i in (0, 1)]
YOKE_BASE_Z0, YOKE_BASE_Z1 = 70.0, 76.0
YOKE_BASE_X0, YOKE_BASE_X1 = -38.0, 31.4
YOKE_BASE_Y0, YOKE_BASE_Y1 = -52.0, 52.0
YOKE_TOP_Z = 226.0
YOKE_BASE_BOLTS = [(-33.5, -47.5), (-33.5, 47.5), (27.5, -47.5), (27.5, 47.5)]  # r=58.1/54.9, clears 608-bearing OD for nuts

# cradle frame
CRADLE_FLOOR_Z0 = BLASTER_Z0 - 4.0                 # follows lowered tilt axis
CRADLE_FLOOR_Z1 = BLASTER_Z0                       # 90.5
CRADLE_Y0, CRADLE_Y1 = -88.0, 100.0
SIDE_WALL_TOP_Z = 129.0  # 42.5 mm above floor; keeps blaster lower-side support
PIVOT_ARM_TOP_Z = 196.0
PIVOT_ARM_BOTTOM_HALF_Y = 28.0
PIVOT_ARM_TOP_HALF_Y = 14.0
PIVOT_ARM_RELIEF_D = 4.2                            # driver/head access through right arm to near tilt M2
MAST_Y0, MAST_Y1 = -82.0, -56.0
BLASTER_TOP_GAP = 6.0                              # platform underside above blaster top (camera screw head + rails)
SHELF_Z0 = BLASTER_Z1 + BLASTER_TOP_GAP             # 261.5
SHELF_Z1 = SHELF_Z0 + 4.0                           # 265.5
SHELF_X0, SHELF_X1 = -50.0, 50.0
SHELF_Y0, SHELF_Y1 = -82.0, 18.0
MAST_PAD_LEFT_X = (-30.4, -20.4)
MAST_PAD_RIGHT_X = (20.4, 30.4)
MAST_PAD_Z0 = SHELF_Z0 - 12.5                      # 249.0
MAST_PAD_Y = (-84.0, -54.0)
PLATFORM_SCREW_YZ = [(-76.0, -25.4), (-62.0, -25.4), (-76.0, 25.4), (-62.0, 25.4)]  # (y, x)
CAMERA_CENTER_XY = (0.0, -5.0)
CAMERA_BODY = (94.0, 24.0, 29.0)                   # C920-class; X width, Y depth, Z height
CAMERA_TRIPOD_D = 6.6                              # 1/4"-20 clearance
CAMERA_TRIPOD_CBORE_D = 12.4
CAMERA_TRIPOD_CBORE_DEPTH = 1.6
PIVOT_BOLT_D = 8.4

# ---------------- reference electronics envelopes ----------------
LIPO_ENV = (105.0, 33.0, 24.0)                     # X len, Y width, Z height
LIPO_CENTER = (0.0, 62.0)
BATTERY_TRAY_INNER = (108.0, 36.0)
BATTERY_TRAY_WALL = 3.0
BATTERY_TRAY_H = 14.0

ADAPTER_ENV = (55.8, 36.6, 11.5)
ADAPTER_CENTER = (-55.0, 15.0)
ADAPTER_HOLE_PITCH = (48.8, 28.8)
ADAPTER_BOSS_H = 5.0

ESP32_ENV = (54.3, 27.94, 10.0)
ESP32_CENTER = (55.0, -52.0)
ALARM_ENV = (40.0, 26.0, 11.0)
ALARM_CENTER = (72.0, 15.0)

# ---------------- automatic fire subsystem (auto-fire upgrade) ----------------
# Trigger actuator: MG90S-class metal-gear micro servo mounted on the right
# side of the tilting cradle, output shaft vertical (+Z), pulling the blaster
# trigger through a short Bowden cable.  The bracket is integrated into
# cradle_frame (no extra printed part).  Datasheet envelope: case 22.8 x 12.4 x
# 28.4 mm, ears 32.1 mm long at 18.5 mm above the base, shaft tip 32.5 mm.
# Servo long axis is along X (ears span X) so the body fits the 17.5 mm aft
# window between the rear mast/cheek sweep and stays clear of the yoke cheek.
TRIG_SERVO_CENTER_XY = (39.5, -51.25)       # output-axis X, Y (modeled on-axis)
TRIG_SERVO_BODY = (22.8, 12.4, 28.5)        # X length, Y width, Z height along shaft
TRIG_SERVO_EARS = (32.1, 12.4, 2.5)         # X over ears, Y width, thickness
TRIG_SERVO_EAR_UNDER_FROM_BOTTOM = 18.5     # ear underside above case bottom
TRIG_SERVO_SHAFT_ABOVE_BOTTOM = 32.5        # spline tip above case bottom
TRIG_SERVO_CASE_TOP_ABOVE_BOTTOM = 28.5
TRIG_SERVO_HORN_LEN = 15.0                  # modeled horn arm radius (for cable)
TRIG_SERVO_HORN_SWEEP_R = 20.0              # conservative horn sweep radius
TRIG_SHELF_Z0, TRIG_SHELF_Z1 = 157.0, 160.0
TRIG_SERVO_BOTTOM_Z = TRIG_SHELF_Z1 - TRIG_SERVO_EAR_UNDER_FROM_BOTTOM
TRIG_SERVO_CASE_TOP_Z = TRIG_SERVO_BOTTOM_Z + TRIG_SERVO_CASE_TOP_ABOVE_BOTTOM
TRIG_SERVO_SHAFT_TIP_Z = TRIG_SERVO_BOTTOM_Z + TRIG_SERVO_SHAFT_ABOVE_BOTTOM
TRIG_SERVO_CUTOUT_XY = (TRIG_SERVO_BODY[0] + 0.4, TRIG_SERVO_BODY[1] + 0.4)
TRIG_SERVO_EAR_HOLE_PITCH = 27.5
TRIG_SERVO_EAR_HOLE_D = 2.4
TRIG_SHELF_X0, TRIG_SHELF_X1 = 20.4, 57.0
TRIG_SHELF_Y0, TRIG_SHELF_Y1 = -60.0, -42.5
TRIG_WEB_X0, TRIG_WEB_X1 = 23.4, 26.9       # overlaps right side wall by 0.5 mm
TRIG_WEB_Y0, TRIG_WEB_Y1 = -60.0, -44.0      # clears tilted sweep of yoke cheek
TRIG_WEB_Z0 = SIDE_WALL_TOP_Z - 1.0         # overlaps wall top by 1.0 mm
TRIG_BOWDEN_CABLE = "2 mm push/pull Bowden cable, clevis at servo horn, adjustable stop at trigger guard"

# Fire-enable board (opto-isolated MOSFET/relay module) in the base bay,
# left of the E-stop body. Its load contact switches blaster drive power;
# ESP32 GPIO26 controls it, while the MG90S trigger servo runs from a separate
# fused 5 V BEC so firmware can actively drive trigger release in SAFE/FAULT.
FIRE_MODULE_ENV = (36.0, 22.0, 12.0)        # X, Y, Z
FIRE_MODULE_CENTER = (-75.5, -50.0)         # x=-93.5..-57.5, y=-61..-39
FIRE_MODULE_SLOTS = [(-85.0, -65.0), (-66.0, -65.0)]  # zip-tie slots in base floor

ESTOP_BODY_D, ESTOP_BODY_DEPTH = 30.0, 82.0
ESTOP_HEAD_D, ESTOP_HEAD_PROTRUDE = 40.0, 12.0
ROCKER_BODY = (22.0, 14.0, 20.0)                   # approx behind-panel depth 20
FUSE_ENV = (44.0, 18.0, 16.0)                      # holder body up to ~16 mm high (not 10)

# ---------------- printing / hardware ----------------
M2_CLEAR_D = 2.4
M3_CLEAR_D = 3.4
M3_INSERT_D, M3_INSERT_HOLE_D = 4.6, 4.0
M4_CLEAR_D = 4.6
M8_CLEAR_D = 8.4
PIVOT_SPACER_R = 6.0                               # OD12: inner-race contact only
FLOOR_CABLE_HOLE = (0.0, -30.0, 12.0)              # pan-cable re-entry grommet through base floor
BLADE_TILT_LIMIT_DEG = 10.0
PAN_SOFT_LIMIT_DEG = 120.0
