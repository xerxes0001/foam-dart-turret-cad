"""Small CadQuery helpers for the turret generator."""
import cadquery as cq


def box(x0, x1, y0, y1, z0, z1):
    return (cq.Workplane("XY")
            .box(x1 - x0, y1 - y0, z1 - z0)
            .translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def _seg(a, b):
    if b < a:
        a, b = b, a
    return a, b


def cyl(x, y, r, z0, z1):
    z0, z1 = _seg(z0, z1)
    return cq.Workplane("XY").add(
        cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1)))


def cyl_x(y, z, r, x0, x1):
    x0, x1 = _seg(x0, x1)
    return cq.Workplane("XY").add(
        cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0)))


def cyl_y(x, z, r, y0, y1):
    y0, y1 = _seg(y0, y1)
    return cq.Workplane("XY").add(
        cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0)))


def rounded_slab(w, d, z0, z1, r):
    """Rounded-rectangle prism centred at X=Y=0, corners radius r."""
    return (cq.Workplane("XY").box(w, d, z1 - z0)
            .edges("|Z").fillet(r)
            .translate((0, 0, (z0 + z1) / 2)))


def rect_tool(x0, x1, y0, y1, z0, z1):
    return box(x0, x1, y0, y1, z0, z1)


def radial_slot(angle_deg, r0, r1, width, z0, z1):
    """Rectangular radial slot (rounded ends left to slicer's wall paths)."""
    length = r1 - r0
    rm = (r0 + r1) / 2
    s = (cq.Workplane("XY").box(length, width, z1 - z0)
         .translate((rm, 0, (z0 + z1) / 2))
         .rotate((0, 0, 0), (0, 0, 1), angle_deg))
    return s


def cut_many(part, tools):
    for t in tools:
        part = part.cut(t)
    return part


def hex_prism(x, y, across_flats, z0, z1):
    """Vertical hexagonal prism centred at (x, y), flats parallel to X."""
    import math
    r = (across_flats / 2.0) / math.cos(math.radians(30.0))
    pts = [(x + r * math.cos(math.radians(60 * i)),
            y + r * math.sin(math.radians(60 * i))) for i in range(6)]
    z0, z1 = _seg(z0, z1)
    return (cq.Workplane("XY").polyline(pts).close().extrude(z1 - z0)
            .translate((0, 0, z0)))
