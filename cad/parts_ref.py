"""Simplified envelope models of bought / reference components (not printed).

Envelopes are conservative collision/clearance aids, not manufacturing CAD
for the purchased parts.  Servo geometry follows the measured STS3215 stack
(tab planes +/-15.9 from axis, horn top +18.7, centre screw +20.2, idler boss
-18.3, connector plugs to about -26.5).
"""
import cadquery as cq
import params as P
from util import box, cyl, cyl_x, cyl_y


def ref_blaster():
    return box(P.BLASTER_X0, P.BLASTER_X1, P.BLASTER_Y0, P.BLASTER_Y1,
               P.BLASTER_Z0, P.BLASTER_Z1)


def ref_webcam():
    cx = P.CAMERA_CENTER_XY[0]
    y0 = P.CAMERA_CENTER_XY[1] - P.CAMERA_BODY[1] / 2
    y1 = P.CAMERA_CENTER_XY[1] + P.CAMERA_BODY[1] / 2
    z0 = P.SHELF_Z1
    body = box(-P.CAMERA_BODY[0] / 2, P.CAMERA_BODY[0] / 2, y0, y1, z0, z0 + P.CAMERA_BODY[2])
    lens = cyl_y(cx, z0 + 14.5, 8.0, y1, y1 + 4.0)
    return body.union(lens)


def ref_servo_pan():
    """Pan STS3215 envelope: case, idler boss and connector bay/plugs."""
    body = box(P.PAN_SERVO_XMIN, P.PAN_SERVO_XMAX, -P.PAN_SERVO_Y, P.PAN_SERVO_Y,
               P.PAN_SERVO_Z0, P.PAN_SERVO_TOP_Z)
    idler = cyl(0.0, 0.0, 3.0, P.PAN_IDLER_BOTTOM_Z, P.PAN_SERVO_Z0 + 0.2)
    bay_bottom = P.PAN_BOTTOM_TAB_Z - P.SERVO_CONNECTOR_BAY_BELOW_BOTTOM_TAB
    bay = box(P.PAN_CONNECTOR_X0, P.PAN_CONNECTOR_X1, -P.PAN_CONNECTOR_HALF_Y,
              P.PAN_CONNECTOR_HALF_Y, bay_bottom, P.PAN_SERVO_Z0 + 0.2)
    plugs = box(P.PAN_PLUG_X0, P.PAN_PLUG_X1, -P.PAN_PLUG_HALF_Y,
                P.PAN_PLUG_HALF_Y, P.PAN_PLUG_BOTTOM_Z, bay_bottom + 0.2)
    return body.union(idler).union(bay).union(plugs)


def ref_horn_pan():
    """Supplied 25T horn above pan servo (top face at z=52.6) + centre screw."""
    horn = cyl(0.0, 0.0, P.HORN_D / 2, P.PAN_HORN_BOTTOM_Z, P.PAN_HORN_TOP_Z)
    screw = cyl(0.0, 0.0, P.HORN_CENTER_SCREW_D / 2, P.PAN_HORN_TOP_Z,
                P.PAN_HORN_CENTER_SCREW_TOP_Z)
    return horn.union(screw)


def ref_servo_tilt():
    """Tilt STS3215 envelope outboard of the right yoke cheek."""
    body = box(P.TILT_SERVO_TOP_TAB_X, P.TILT_SERVO_CASE_X1,
               -P.SERVO_W / 2, P.SERVO_W / 2,
               P.TILT_AXIS_Z - P.SERVO_SHAFT_FROM_END,
               P.TILT_AXIS_Z + (P.SERVO_L - P.SERVO_SHAFT_FROM_END))
    idler = cyl_x(0.0, P.TILT_AXIS_Z, 3.0, P.TILT_SERVO_CASE_X1 - 0.5,
                  P.TILT_SERVO_IDLER_END_X)
    # connector bay and mated plugs are on the bottom-tab/outboard side
    bay_dx = P.TILT_SERVO_IDLER_END_X - P.TILT_SERVO_CASE_X1  # 3.9
    bay = box(P.TILT_SERVO_CASE_X1 - 0.2, P.TILT_SERVO_IDLER_END_X,
              -P.PAN_CONNECTOR_HALF_Y, P.PAN_CONNECTOR_HALF_Y,
              P.TILT_AXIS_Z + 16.6, P.TILT_AXIS_Z + 29.9)
    plugs = box(P.TILT_SERVO_IDLER_END_X - 0.2, P.TILT_SERVO_PLUG_END_X,
                -P.PAN_PLUG_HALF_Y, P.PAN_PLUG_HALF_Y,
                P.TILT_AXIS_Z + 11.0, P.TILT_AXIS_Z + 17.2)
    return body.union(idler).union(bay).union(plugs)


def ref_horn_tilt():
    """Supplied tilt horn (x=28.6..31.4) and protruding centre screw head."""
    horn = cyl_x(0.0, P.TILT_AXIS_Z, P.HORN_D / 2, P.TILT_HORN_FACE_X, P.TILT_HORN_BACK_X)
    screw = cyl_x(0.0, P.TILT_AXIS_Z, P.HORN_CENTER_SCREW_D / 2,
                  P.TILT_HORN_SCREW_TOP_X, P.TILT_HORN_SCREW_BOTTOM_X)
    return horn.union(screw)


def ref_lazy_susan():
    outer = cyl(0.0, 0.0, P.BEARING_OD / 2, P.BEARING_Z0, P.BEARING_Z1)
    return outer.cut(cyl(0.0, 0.0, P.BEARING_ID / 2, P.BEARING_Z0 - 1, P.BEARING_Z1 + 1))


def ref_608zz():
    x0 = P.YOKE_LEFT_OUTER_X + 1.0
    x1 = x0 + 7.0
    outer = cyl_x(0.0, P.TILT_AXIS_Z, 11.0, x0, x1)
    return outer.cut(cyl_x(0.0, P.TILT_AXIS_Z, 4.0, x0 - 1, x1 + 1))


def ref_pivot_bolt():
    """Countersunk M8 x 30 pivot bolt, washer and nyloc nut approximation."""
    # slightly undersized 90-degree cone inside the cut conical seat
    head_cone = cq.Solid.makeCone(7.85, 4.1, 3.75,
                                  cq.Vector(P.CRADLE_LEFT_X1 - 0.02, 0.0, P.TILT_AXIS_Z),
                                  cq.Vector(-1, 0, 0))
    head = cq.Workplane("XY").add(head_cone)
    shank = cyl_x(0.0, P.TILT_AXIS_Z, 4.0, -50.4, P.CRADLE_LEFT_X1 - 3.75)
    washer = cyl_x(0.0, P.TILT_AXIS_Z, 8.0, P.YOKE_LEFT_OUTER_X - 1.6, P.YOKE_LEFT_OUTER_X)
    nut = cyl_x(0.0, P.TILT_AXIS_Z, 7.0, P.YOKE_LEFT_OUTER_X - 9.6, P.YOKE_LEFT_OUTER_X - 1.6)
    return head.union(shank).union(washer).union(nut)


def ref_lipo():
    sx, sy, sz = P.LIPO_ENV
    cx, cy = P.LIPO_CENTER
    return box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2,
               P.BOTTOM_Z1, P.BOTTOM_Z1 + sz)


def ref_adapter():
    sx, sy, sz = P.ADAPTER_ENV
    cx, cy = P.ADAPTER_CENTER
    z0 = P.BOTTOM_Z1 + P.ADAPTER_BOSS_H
    return box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, z0, z0 + sz)


def ref_esp32():
    sx, sy, sz = P.ESP32_ENV
    cx, cy = P.ESP32_CENTER
    return box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2,
               P.BOTTOM_Z1, P.BOTTOM_Z1 + sz)


def ref_alarm():
    sx, sy, sz = P.ALARM_ENV
    cx, cy = P.ALARM_CENTER
    return box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2,
               P.BOTTOM_Z1, P.BOTTOM_Z1 + sz)


def ref_fuse_holder():
    return box(70.0, 88.0, 39.0, 83.0, P.BOTTOM_Z1, P.BOTTOM_Z1 + P.FUSE_ENV[2])


def ref_estop():
    x, z = P.ESTOP_X, P.ESTOP_Z
    depth = P.ESTOP_BODY_DEPTH
    y_inner = -P.BASE_W / 2 + P.WALL_T       # -96
    body = cyl_y(x, z, P.ESTOP_BODY_D / 2, y_inner, y_inner + depth)  # -96 .. -14
    head = cyl_y(x, z, P.ESTOP_HEAD_D / 2, -P.BASE_W / 2 - P.ESTOP_HEAD_PROTRUDE, -P.BASE_W / 2)
    return body.union(head)


def ref_trigger_servo():
    """MG90S-class trigger servo envelope at the cradle bracket + horn."""
    cx, cy = P.TRIG_SERVO_CENTER_XY
    bx, by, bz = P.TRIG_SERVO_BODY
    z0, z1 = P.TRIG_SERVO_BOTTOM_Z, P.TRIG_SERVO_CASE_TOP_Z
    body = box(cx - bx / 2, cx + bx / 2, cy - by / 2, cy + by / 2, z0, z1)
    ex, ey, et = P.TRIG_SERVO_EARS
    ears = box(cx - ex / 2, cx + ex / 2, cy - ey / 2, cy + ey / 2,
               P.TRIG_SHELF_Z1, P.TRIG_SHELF_Z1 + et)
    shaft = cyl(cx, cy, 2.6, z1, P.TRIG_SERVO_SHAFT_TIP_Z)
    hub = cyl(cx, cy, 4.6, z1, z1 + 3.4)
    arm = box(cx - 2.6, cx + 2.6, cy, cy + P.TRIG_SERVO_HORN_LEN,
              z1 + 0.4, z1 + 3.0)
    return body.union(ears).union(shaft).union(hub).union(arm)


def ref_fire_module():
    """Fire-enable opto-isolated MOSFET/relay board envelope in base bay."""
    sx, sy, sz = P.FIRE_MODULE_ENV
    cx, cy = P.FIRE_MODULE_CENTER
    return box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2,
               P.BOTTOM_Z1, P.BOTTOM_Z1 + sz)


def ref_rocker():
    x, z = P.SWITCH_X, P.SWITCH_Z
    y_panel_inner = -P.BASE_W / 2 + P.WALL_T - 1.5  # panel pocket inner face -97.5
    body = box(x - P.SWITCH_CUT_W / 2 + 0.2, x + P.SWITCH_CUT_W / 2 - 0.2,
               y_panel_inner, y_panel_inner + 20.0,
               z - P.SWITCH_CUT_H / 2 + 0.2, z + P.SWITCH_CUT_H / 2 - 0.2)
    bezel = box(x - 13.0, x + 13.0, -P.BASE_W / 2 - 2.0, -P.BASE_W / 2,
                z - 14.0, z + 14.0)
    return body.union(bezel)
