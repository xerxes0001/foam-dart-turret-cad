"""Tilt yoke, pivot spacer, and combined blaster cradle / camera bracket."""
import cadquery as cq
import params as P
from util import box, cyl, cyl_x


def pivot_spacer():
    """Printed spacer between left cradle plate and 608ZZ inner race (print 1)."""
    part = cyl_x(0.0, P.TILT_AXIS_Z, P.PIVOT_SPACER_R, P.LEFT_SPACER_X0, P.LEFT_SPACER_X1)
    part = part.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.M8_CLEAR_D / 2,
                          P.LEFT_SPACER_X0 - 1, P.LEFT_SPACER_X1 + 1))
    return part


def yoke():
    """Single-print U-shaped pan yoke: base plate + asymmetric cheeks.
    Left cheek houses press-fit 608ZZ; right cheek carries the tilt STS3215."""
    part = box(P.YOKE_BASE_X0, P.YOKE_BASE_X1, P.YOKE_BASE_Y0, P.YOKE_BASE_Y1,
               P.YOKE_BASE_Z0, P.YOKE_BASE_Z1)
    # cheeks
    part = part.union(box(P.YOKE_LEFT_OUTER_X, P.YOKE_LEFT_INNER_X,
                          -34.0, 34.0, P.YOKE_BASE_Z0, P.YOKE_TOP_Z))
    part = part.union(box(P.YOKE_RIGHT_INNER_X, P.YOKE_RIGHT_OUTER_X,
                          -34.0, 34.0, P.YOKE_BASE_Z0, P.YOKE_TOP_Z))

    # left cheek: 608ZZ blind press-fit pocket (from inner face), through hole in 1 mm wall
    part = part.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.LEFT_BEARING_POCKET_D / 2,
                          P.YOKE_LEFT_OUTER_X + 1.0, P.YOKE_LEFT_INNER_X + 0.6))
    part = part.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.M8_CLEAR_D / 2 + 0.15,
                          P.YOKE_LEFT_OUTER_X - 1.0, P.YOKE_LEFT_OUTER_X + 1.0))

    # right cheek: central clearance hole for horn and cradle coupler boss
    part = part.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.RIGHT_CHEEK_HOLE_D / 2,
                          P.YOKE_RIGHT_INNER_X - 1.0, P.YOKE_RIGHT_OUTER_X + 1.0))

    # four M2 clearance holes into tilt-servo top tabs; counterbored from inner face
    for y, z in P.TILT_SERVO_M2_YZ:
        part = part.cut(cyl_x(y, z, P.M2_CLEAR_D / 2, P.YOKE_RIGHT_INNER_X - 1, P.YOKE_RIGHT_OUTER_X + 1))
        part = part.cut(cyl_x(y, z, 2.0, P.YOKE_RIGHT_INNER_X - 0.2, P.YOKE_RIGHT_INNER_X + 2.0))

    # four M3 clearance holes through yoke base for turntable bolts
    for x, y in P.YOKE_BASE_BOLTS:
        part = part.cut(cyl(x, y, P.M3_CLEAR_D / 2, P.YOKE_BASE_Z0 - 1, P.YOKE_BASE_Z1 + 1))
    return part


def cradle_frame():
    """Single-print tilting cradle: floor, trough walls, pivot arms carrying the
    tilt servo horn (right) and 608ZZ pivot (left), rear camera masts, and
    camera shelf with 1/4-20 clearance hole."""
    part = box(-25.4, 23.9, P.CRADLE_Y0, P.CRADLE_Y1,
               P.CRADLE_FLOOR_Z0, P.CRADLE_FLOOR_Z1)

    # trough side walls (up to z=129)
    part = part.union(box(P.CRADLE_LEFT_X0, P.CRADLE_LEFT_X1,
                          P.CRADLE_Y0, P.CRADLE_Y1, P.CRADLE_FLOOR_Z0, P.SIDE_WALL_TOP_Z))
    part = part.union(box(P.CRADLE_RIGHT_X0, P.CRADLE_RIGHT_X1,
                          P.CRADLE_Y0, P.CRADLE_Y1, P.CRADLE_FLOOR_Z0, P.SIDE_WALL_TOP_Z))

    # compact tapered pivot supports (no overhang; open sides for trigger/Bowden access and tilt M2 driver relief).
    # They rise from the side-wall top, not from the floor, and stop at z=196 so
    # the far servo M2 pair (z=202) is reachable from the inboard side.
    def _arm_polygon(x0, x1):
        z0 = P.SIDE_WALL_TOP_Z - 1.0
        z1 = P.PIVOT_ARM_TOP_Z
        pts = [(-P.PIVOT_ARM_BOTTOM_HALF_Y, z0), (P.PIVOT_ARM_BOTTOM_HALF_Y, z0),
               (P.PIVOT_ARM_TOP_HALF_Y, z1), (-P.PIVOT_ARM_TOP_HALF_Y, z1)]
        return (cq.Workplane("YZ").workplane(offset=x0)
                .polyline(pts).close().extrude(x1 - x0))
    part = part.union(_arm_polygon(P.PIVOT_LEFT_X0, P.CRADLE_LEFT_X1))
    part = part.union(_arm_polygon(P.CRADLE_RIGHT_X0, P.CRADLE_RIGHT_X1))

    # rear camera masts (outside blaster width) up to top mounting pads z=261.5
    part = part.union(box(P.CRADLE_LEFT_X0, P.CRADLE_LEFT_X1,
                          P.MAST_Y0, P.MAST_Y1, P.CRADLE_FLOOR_Z0, P.MAST_PAD_Z0 + 0.3))
    part = part.union(box(P.CRADLE_RIGHT_X0, P.CRADLE_RIGHT_X1,
                          P.MAST_Y0, P.MAST_Y1, P.CRADLE_FLOOR_Z0, P.MAST_PAD_Z0 + 0.3))
    # widened top pads carry M3 heat-set inserts for the separate camera platform
    part = part.union(box(P.MAST_PAD_LEFT_X[0], P.MAST_PAD_LEFT_X[1],
                          P.MAST_PAD_Y[0], P.MAST_PAD_Y[1], P.MAST_PAD_Z0, P.SHELF_Z0))
    part = part.union(box(P.MAST_PAD_RIGHT_X[0], P.MAST_PAD_RIGHT_X[1],
                          P.MAST_PAD_Y[0], P.MAST_PAD_Y[1], P.MAST_PAD_Z0, P.SHELF_Z0))
    for y, x in P.PLATFORM_SCREW_YZ:
        part = part.cut(cyl(x, y, P.M3_INSERT_HOLE_D / 2,
                            P.SHELF_Z0 - 7.2, P.SHELF_Z0 + 1.0))

    # left pivot: M8 clearance + 90-degree conical seat for ISO10642 M8x30
    # flat-head (head dia 16, cone opening at inner face, through hole dia 8.4)
    part = part.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.PIVOT_BOLT_D / 2,
                          P.PIVOT_LEFT_X0 - 1, P.CRADLE_LEFT_X1 + 1))
    cone_m8 = cq.Solid.makeCone(8.0, 4.2, 3.8,
                                cq.Vector(P.CRADLE_LEFT_X1, 0.0, P.TILT_AXIS_Z),
                                cq.Vector(-1, 0, 0))
    part = part.cut(cq.Workplane("XY").add(cone_m8))

    # driver/head access holes through the right arm for the near tilt-servo M2 pair
    for sy in (-1, 1):
        part = part.cut(cyl_x(sy * P.SERVO_TOP_HOLE_DY / 2,
                              P.TILT_AXIS_Z + P.SERVO_TOP_SHAFT_OFFSET,
                              P.PIVOT_ARM_RELIEF_D / 2,
                              P.CRADLE_RIGHT_X0 - 1, P.CRADLE_RIGHT_X1 + 0.05))

    # right pivot arm: integral D20 coupler boss passes through the right yoke
    # cheek hole to meet the measured tilt-horn top face at x=28.6
    part = part.union(cyl_x(0.0, P.TILT_AXIS_Z, P.CRADLE_HORN_BOSS_R,
                            P.CRADLE_RIGHT_X1 - 0.2, P.CRADLE_HORN_BOSS_X1))

    # right pivot arm: horn coupler boss centre access hole + PCD14 horn holes
    # on 45 deg diagonals (+/-4.95, +/-4.95); 90-degree conical seats 1.3 deep
    part = part.cut(cyl_x(0.0, P.TILT_AXIS_Z, P.CRADLE_HORN_CENTER_HOLE_D / 2,
                          P.CRADLE_RIGHT_X0 - 1, P.CRADLE_HORN_BOSS_X1 + 1))
    for dy, dz in P.HORN_HOLES_UV:
        zc = P.TILT_AXIS_Z + dz
        part = part.cut(cyl_x(dy, zc, 1.7,
                              P.CRADLE_RIGHT_X0 - 1, P.CRADLE_HORN_BOSS_X1 + 1))
        # 90-degree conical seat for an ISO 10642 M3 flat-head screw (head dia 6.0)
        cone = cq.Solid.makeCone(P.CRADLE_HORN_CBORE_D / 2, 1.7,
                                 P.CRADLE_HORN_CBORE_DEPTH,
                                 cq.Vector(P.CRADLE_RIGHT_X0, dy, zc),
                                 cq.Vector(1, 0, 0))
        part = part.cut(cq.Workplane("XY").add(cone))

    # strap slots through side walls at two longitudinal stations
    for y in (-64.0, 74.0):
        xa, xb = sorted((P.CRADLE_LEFT_X0 - 1, P.CRADLE_LEFT_X1 + 1))
        part = part.cut(box(xa, xb, y - 2.5, y + 2.5, 100.0, 108.0))
        xa, xb = sorted((P.CRADLE_RIGHT_X0 - 1, P.CRADLE_RIGHT_X1 + 1))
        part = part.cut(box(xa, xb, y - 2.5, y + 2.5, 100.0, 108.0))
        # matching floor slots for straps passing under the blaster
        for x in (-15.0, 14.0):
            part = part.cut(box(x - 2.5, x + 2.5, y - 7.5, y + 7.5,
                                P.CRADLE_FLOOR_Z0 - 1, P.CRADLE_FLOOR_Z1 + 1))

    # webcam cable tie-down holes through the rear masts
    for z in (216.0, 230.0, 242.0):
        for x0, x1 in ((P.CRADLE_LEFT_X0 - 1, P.CRADLE_LEFT_X1 + 1),
                       (P.CRADLE_RIGHT_X0 - 1, P.CRADLE_RIGHT_X1 + 1)):
            part = part.cut(cyl_x(-70.0, z, 2.0, x0, x1))

    # auto-fire trigger servo bracket: right-side riser + shelf in the clear
    # aft window between the rear mast and the swept yoke cheek, outboard of
    # the blaster.  The MG90S sits in the shelf cutout, ears on top of the
    # shelf (long axis along X), shaft up.  The shelf/web stay aft of y=-42.5
    # so the tilting cradle clear the static right yoke cheek (y=-34) at +/-10 deg.
    part = part.union(box(P.TRIG_WEB_X0, P.TRIG_WEB_X1,
                          P.TRIG_WEB_Y0, P.TRIG_WEB_Y1,
                          P.TRIG_WEB_Z0, P.TRIG_SHELF_Z0 + 0.2))
    part = part.union(box(P.TRIG_SHELF_X0, P.TRIG_SHELF_X1,
                          P.TRIG_SHELF_Y0, P.TRIG_SHELF_Y1,
                          P.TRIG_SHELF_Z0, P.TRIG_SHELF_Z1))
    scx, scy = P.TRIG_SERVO_CENTER_XY
    cut_x, cut_y = P.TRIG_SERVO_CUTOUT_XY
    part = part.cut(box(scx - cut_x / 2, scx + cut_x / 2,
                        scy - cut_y / 2, scy + cut_y / 2,
                        P.TRIG_SHELF_Z0 - 1, P.TRIG_SHELF_Z1 + 1))
    # two M2 mounting holes for the servo ears (screws from below + M2 nuts)
    for dx in (-P.TRIG_SERVO_EAR_HOLE_PITCH / 2, P.TRIG_SERVO_EAR_HOLE_PITCH / 2):
        part = part.cut(cyl(scx + dx, scy, P.TRIG_SERVO_EAR_HOLE_D / 2,
                            P.TRIG_SHELF_Z0 - 1, P.TRIG_SHELF_Z1 + 1))
    return part


def camera_platform():
    """Separate 100 x 100 x 4 mm camera shelf; bolts to the cradle mast pads.
    Has 1/4-20 tripod clearance hole with underside counterbore at camera centre."""
    part = box(P.SHELF_X0, P.SHELF_X1, P.SHELF_Y0, P.SHELF_Y1, P.SHELF_Z0, P.SHELF_Z1)
    # rounded plan corners are optional; add vertical corner fillets if valid
    for y, x in P.PLATFORM_SCREW_YZ:
        part = part.cut(cyl(x, y, P.M3_CLEAR_D / 2, P.SHELF_Z0 - 1, P.SHELF_Z1 + 1))
        part = part.cut(cyl(x, y, 3.1, P.SHELF_Z1 - 2.0, P.SHELF_Z1 + 1))
    cx, cy = P.CAMERA_CENTER_XY
    part = part.cut(cyl(cx, cy, P.CAMERA_TRIPOD_D / 2, P.SHELF_Z0 - 1, P.SHELF_Z1 + 1))
    part = part.cut(cyl(cx, cy, P.CAMERA_TRIPOD_CBORE_D / 2, P.SHELF_Z0 - 0.5,
                        P.SHELF_Z0 + P.CAMERA_TRIPOD_CBORE_DEPTH))
    return part
