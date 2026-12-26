"""Base, pan drive, and deck printable parts."""
import cadquery as cq
import params as P
from util import box, cyl, cyl_x, cyl_y, rounded_slab, radial_slot, cut_many, hex_prism


def foot():
    """One TPU/PLA rubber-like foot (print 4). Origin at centre, z=0..4."""
    return (cq.Workplane("XY").circle(P.FOOT_D / 2).extrude(P.FOOT_H)
            .faces(">Z").edges().chamfer(1.2))


def base_bottom_plate():
    """200 x 200 mm base floor with integral battery tray, adapter bosses,
    strap slots and corner/pan-bracket screw holes. Assembly coords z=10..28."""
    part = rounded_slab(P.BASE_W, P.BASE_W, P.BOTTOM_Z0, P.BOTTOM_Z1, P.BASE_R)

    # Battery tray walls at front centre: inner 108 x 36, wall 3, height 14
    cx, cy = P.LIPO_CENTER
    ix, iy = P.BATTERY_TRAY_INNER[0] / 2, P.BATTERY_TRAY_INNER[1] / 2
    w = P.BATTERY_TRAY_WALL
    tray_outer = box(cx - ix - w, cx + ix + w, cy - iy - w, cy + iy + w,
                     P.BOTTOM_Z1, P.BOTTOM_Z1 + P.BATTERY_TRAY_H)
    tray_inner = box(cx - ix, cx + ix, cy - iy, cy + iy,
                     P.BOTTOM_Z1 - 0.1, P.BOTTOM_Z1 + P.BATTERY_TRAY_H + 1)
    part = part.union(tray_outer.cut(tray_inner))
    # XT60 lead exit notches through both end walls near the top of the tray
    for xc in (cx - ix - w / 2, cx + ix + w / 2):
        part = part.cut(box(xc - w, xc + w, cy - 6.0, cy + 6.0,
                            P.BOTTOM_Z1 + P.BATTERY_TRAY_H - 6.0,
                            P.BOTTOM_Z1 + P.BATTERY_TRAY_H + 1.0))

    # Adapter stand-off bosses (z=8..13) and through holes for M3 screws
    ax, ay = P.ADAPTER_CENTER
    hx, hy = P.ADAPTER_HOLE_PITCH[0] / 2, P.ADAPTER_HOLE_PITCH[1] / 2
    adapter_pts = [(ax - hx, ay - hy), (ax + hx, ay - hy),
                   (ax - hx, ay + hy), (ax + hx, ay + hy)]
    for x, y in adapter_pts:
        part = part.union(cyl(x, y, 4.0, P.BOTTOM_Z1, P.BOTTOM_Z1 + P.ADAPTER_BOSS_H))
        part = part.cut(cyl(x, y, P.M3_CLEAR_D / 2, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + P.ADAPTER_BOSS_H + 1))

    # Corner M3 holes (with underside counterbores)
    for x, y in P.SHELL_BOSS_XY:
        part = part.cut(cyl(x, y, P.M3_CLEAR_D / 2, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + 1))
        part = part.cut(cyl(x, y, 3.2, P.BOTTOM_Z0 - 1, P.BOTTOM_Z0 + 2.2))

    # Pan bracket M3 mounting holes + underside counterbores
    for x, y in P.PAN_BRACKET_M3:
        part = part.cut(cyl(x, y, P.M3_CLEAR_D / 2, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + 1))
        part = part.cut(cyl(x, y, 3.2, P.BOTTOM_Z0 - 1, P.BOTTOM_Z0 + 2.2))

    # Pan-servo bottom-tab M2 access holes through the floor (driven from below)
    for x, y in P.PAN_BOTTOM_HOLES:
        part = part.cut(cyl(x, y, P.M2_CLEAR_D / 2, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + 1))

    # Pan cable re-entry grommet hole from under-floor space into electronics cavity
    gx, gy, gd = P.FLOOR_CABLE_HOLE
    part = part.cut(cyl(gx, gy, gd / 2, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + 1))

    # Strap / zip-tie slots for ESP32 and LiPo alarm (6 x 3 mm through floor)
    for (x, y) in [(35, -68), (75, -68), (35, -36), (75, -36)]:
        part = part.cut(box(x - 3, x + 3, y - 1.5, y + 1.5, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + 1))
    for (x, y) in [(72, -2), (72, 32)]:
        part = part.cut(box(x - 3, x + 3, y - 1.5, y + 1.5, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + 1))

    # Fire-enable board retention slots (left-front, clear of pan bracket/LiPo)
    for (x, y) in P.FIRE_MODULE_SLOTS:
        part = part.cut(box(x - 3, x + 3, y - 1.5, y + 1.5, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + 1))

    # Under-servo cable well: lets the pan servo plugs (bottom ~z=7.4) pass
    # through the pan bracket and floor, then bend in the 10 mm under-floor space.
    part = part.cut(box(10.7, 30.3, -10.3, 10.3, P.BOTTOM_Z0 - 1, P.BOTTOM_Z1 + 1))

    return part


def base_shell():
    """Perimeter shell (200x200 R24, 4 mm wall, z=14..52) with rear panel
    cut-outs, vents, USB grommet hole and four internal corner bosses."""
    outer = rounded_slab(P.BASE_W, P.BASE_W, P.SHELL_Z0, P.SHELL_Z1, P.BASE_R)
    inner = rounded_slab(P.BASE_W - 2 * P.WALL_T, P.BASE_W - 2 * P.WALL_T,
                         P.SHELL_Z0 - 1, P.SHELL_Z1 + 1, P.BASE_R - P.WALL_T)
    part = outer.cut(inner)

    # Corner bosses (top and bottom M3 heat-set insert holes)
    for x, y in P.SHELL_BOSS_XY:
        part = part.union(cyl(x, y, P.SHELL_BOSS_D / 2, P.SHELL_Z0, P.SHELL_Z1))
        part = part.cut(cyl(x, y, P.M3_INSERT_HOLE_D / 2, P.SHELL_Z1 - 6.7, P.SHELL_Z1 + 1))
        part = part.cut(cyl(x, y, P.M3_INSERT_HOLE_D / 2, P.SHELL_Z0 - 1, P.SHELL_Z0 + 6.7))

    # Rear e-stop hole (panel outer face y=-100)
    part = part.cut(cyl_y(P.ESTOP_X, P.ESTOP_Z, P.ESTOP_CUT_D / 2, -P.BASE_W / 2 - 2, -P.BASE_W / 2 + 5))

    # Rear rocker-switch cut-out; inner 1.5 mm recess so panel is 2.5 mm thick
    sw_x, sw_z = P.SWITCH_X, P.SWITCH_Z
    part = part.cut(box(sw_x - P.SWITCH_CUT_W / 2, sw_x + P.SWITCH_CUT_W / 2,
                        -P.BASE_W / 2 - 2, -P.BASE_W / 2 + 5,
                        sw_z - P.SWITCH_CUT_H / 2, sw_z + P.SWITCH_CUT_H / 2))
    part = part.cut(box(sw_x - 13.0, sw_x + 13.0,
                        -P.BASE_W / 2 + P.WALL_T - 1.5, -P.BASE_W / 2 + P.WALL_T + 0.1,
                        sw_z - 14.0, sw_z + 14.0))

    # USB cable entry hole through +X wall
    xwall, uy, uz, ud = P.USB_HOLE
    part = part.cut(cyl_x(uy, uz, ud / 2, xwall - P.WALL_T - 2, xwall + 2))

    # Side ventilation slots on both X walls (positive-Y half, well clear of USB)
    for side in (-1, 1):
        xa, xb = sorted((side * (P.BASE_W / 2 - P.WALL_T - 1.0), side * (P.BASE_W / 2 + 1.0)))
        for y in (18, 30, 42, 54, 66):
            part = part.cut(box(xa, xb, y - 2.5, y + 2.5, 28.0, 46.0))
    return part


def top_deck():
    """Top deck z=52..56: centre clearance, 8 lazy-susan slots, corner fixings,
    tilt-servo cable pass hole and two tie-down anchor holes."""
    part = rounded_slab(P.BASE_W, P.BASE_W, P.DECK_Z0, P.DECK_Z1, P.BASE_R)
    part = part.cut(cyl(0, 0, P.DECK_HOLE_D / 2, P.DECK_Z0 - 1, P.DECK_Z1 + 1))
    for a in P.TURN_SLOT_ANGLES:
        part = part.cut(radial_slot(a, P.TURN_SLOT_R0, P.TURN_SLOT_R1, P.TURN_SLOT_W,
                                   P.DECK_Z0 - 1, P.DECK_Z1 + 1))
    for x, y in P.DECK_CORNER_HOLES:
        part = part.cut(cyl(x, y, 1.8, P.DECK_Z0 - 1, P.DECK_Z1 + 1))
        part = part.cut(cyl(x, y, 3.2, P.DECK_Z1 - 2.5, P.DECK_Z1 + 1))
    hx, hy, hd = P.DECK_CABLE_HOLE
    part = part.cut(cyl(hx, hy, hd / 2, P.DECK_Z0 - 1, P.DECK_Z1 + 1))
    # tie-down anchor holes
    for (x, y) in [(72, -60), (80, -68)]:
        part = part.cut(cyl(x, y, 1.7, P.DECK_Z0 - 1, P.DECK_Z1 + 1))
    return part


def pan_servo_bracket():
    """4 mm plate directly on the base floor, z=14..18. Supports the pan
    STS3215 bottom tabs at z=18; T-window clears the idler boss, connector
    bay and plug bodies. Includes four bottom-tab M2 clearance holes and four
    M3 mounting holes shared with the base floor."""
    x0, x1, y0, y1 = P.PAN_BRACKET_X0, P.PAN_BRACKET_X1, P.PAN_BRACKET_Y0, P.PAN_BRACKET_Y1
    part = (cq.Workplane("XY").box(x1 - x0, y1 - y0, P.PAN_BRACKET_Z1 - P.PAN_BRACKET_Z0)
            .edges("|Z").fillet(4.0)
            .translate(((x0 + x1) / 2, 0, (P.PAN_BRACKET_Z0 + P.PAN_BRACKET_Z1) / 2)))
    z0, z1 = P.PAN_BRACKET_Z0 - 1, P.PAN_BRACKET_Z1 + 1
    # main idler-boss window and wider plug/connector window (T-shape)
    part = part.cut(box(-6.0, 10.5, -7.5, 7.5, z0, z1))
    part = part.cut(box(10.5, 30.3, -10.2, 10.2, z0, z1))
    # four M2 clearance holes for bottom-tab self-tapping screws (from below)
    for x, y in P.PAN_BOTTOM_HOLES:
        part = part.cut(cyl(x, y, P.M2_CLEAR_D / 2, z0, z1))
    # four M3 clearance holes for bottom-plate mounting
    for x, y in P.PAN_BRACKET_M3:
        part = part.cut(cyl(x, y, P.M3_CLEAR_D / 2, z0, z1))
    return part


def turntable():
    """Rotating table: 176 mm disc (z=64..70) with 44 mm drive hub down to the
    measured horn top face (z=52.6). Deep top counterbores suit M3x6 socket
    head screws into the supplied horn (4.0 mm clamp + 2.0 mm thread). Horn
    holes are on PCD14 at 45 deg diagonals: (+/-4.95, +/-4.95)."""
    plate = cyl(0, 0, P.TURN_D / 2, P.TURN_Z0, P.TURN_Z1)
    hub = cyl(0, 0, P.TURN_HUB_D / 2, P.TURN_HUB_BOTTOM_Z, P.TURN_Z0 + 0.5)
    part = plate.union(hub)

    # central clearance recess for the horn centre screw head (top at z=54.1)
    part = part.cut(cyl(0, 0, 4.5, P.TURN_HUB_BOTTOM_Z - 0.2,
                        P.TURN_HUB_BOTTOM_Z + P.TURN_CENTER_RECESS_DEPTH))

    # four M3 horn mounting holes on PCD14 diagonals, deep counterbores from top
    for x, y in P.HORN_HOLES_UV:
        part = part.cut(cyl(x, y, 1.7, P.TURN_HUB_BOTTOM_Z - 0.2, P.TURN_Z1 + 1))
        part = part.cut(cyl(x, y, P.TURN_HORN_COUNTERBORE_D / 2,
                            P.TURN_Z1 - P.TURN_HORN_COUNTERBORE_DEPTH, P.TURN_Z1 + 1))

    # eight radial lazy-susan mounting slots
    for a in P.TURN_SLOT_ANGLES:
        part = part.cut(radial_slot(a, P.TURN_SLOT_R0, P.TURN_SLOT_R1, P.TURN_SLOT_W,
                                   P.TURN_Z0 - 1, P.TURN_Z1 + 1))

    # yoke-to-turntable bolts: clearance holes + captive M3 hex-nut pockets
    # opening on the underside (print: open upward, easy vertical walls)
    for x, y in P.YOKE_BASE_BOLTS:
        part = part.cut(cyl(x, y, P.M3_CLEAR_D / 2, P.TURN_Z0 - 1, P.TURN_Z1 + 1))
        part = part.cut(hex_prism(x, y, P.TURN_NUT_ACROSS_FLATS,
                                  P.TURN_Z0 - 1.0,
                                  P.TURN_Z0 + P.TURN_NUT_POCKET_DEPTH))
    return part
