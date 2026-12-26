"""Static pairwise interference check across all printed parts and reference envelopes.

Run from the project root:  python3 cad/check_static.py
Writes static_collision_report.json.  Pairs whose bounding boxes overlap are
intersected with OpenCascade; any overlap volume > 2 mm^3 is flagged.  Touching
faces and intentional press/screw interfaces have zero-volume intersection and
are not flagged.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "cad"))

import params as P  # noqa: E402
import parts_base as B  # noqa: E402
import parts_motion as M  # noqa: E402
import parts_ref as R  # noqa: E402

THRESHOLD_MM3 = 2.0


def build_shapes():
    shapes = {
        "PRINT_base_bottom_plate": B.base_bottom_plate(),
        "PRINT_base_shell": B.base_shell(),
        "PRINT_top_deck": B.top_deck(),
        "PRINT_pan_servo_bracket": B.pan_servo_bracket(),
        "PRINT_turntable": B.turntable(),
        "PRINT_yoke": M.yoke(),
        "PRINT_pivot_spacer": M.pivot_spacer(),
        "PRINT_cradle_frame": M.cradle_frame(),
        "PRINT_camera_platform": M.camera_platform(),
        "REF_blaster": R.ref_blaster(),
        "REF_webcam": R.ref_webcam(),
        "REF_pan_servo": R.ref_servo_pan(),
        "REF_pan_horn": R.ref_horn_pan(),
        "REF_tilt_servo": R.ref_servo_tilt(),
        "REF_tilt_horn": R.ref_horn_tilt(),
        "REF_lazy_susan": R.ref_lazy_susan(),
        "REF_608zz": R.ref_608zz(),
        "REF_pivot_bolt": R.ref_pivot_bolt(),
        "REF_lipo": R.ref_lipo(),
        "REF_adapter": R.ref_adapter(),
        "REF_esp32": R.ref_esp32(),
        "REF_alarm": R.ref_alarm(),
        "REF_fuse_holder": R.ref_fuse_holder(),
        "REF_estop": R.ref_estop(),
        "REF_rocker": R.ref_rocker(),
        "REF_trigger_servo": R.ref_trigger_servo(),
        "REF_fire_enable_module": R.ref_fire_module(),
    }
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)], 1):
        shapes[f"PRINT_foot{i}"] = B.foot().translate((sx * P.FOOT_XY, sy * P.FOOT_XY, 0))
    return shapes


def main():
    shapes = build_shapes()
    names = list(shapes)
    solids = {n: s.val() for n, s in shapes.items()}
    bbs = {}
    for n, s in solids.items():
        b = s.BoundingBox()
        bbs[n] = (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)

    def bb_overlap(a, b, margin=0.02):
        a, b = bbs[a], bbs[b]
        return not (a[1] <= b[0] + margin or b[1] <= a[0] + margin
                    or a[3] <= b[2] + margin or b[3] <= a[2] + margin
                    or a[5] <= b[4] + margin or b[5] <= a[4] + margin)

    checked = 0
    flagged = []
    errors = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if not bb_overlap(a, b):
                continue
            checked += 1
            try:
                inter = solids[a].intersect(solids[b])
                vol = abs(inter.Volume()) if inter else 0.0
            except Exception as exc:  # pragma: no cover - diagnostic path
                errors.append({"pair": [a, b], "error": str(exc)})
                continue
            if vol > THRESHOLD_MM3:
                flagged.append({"pair": [a, b], "overlap_mm3": round(vol, 3)})

    flagged.sort(key=lambda x: -x["overlap_mm3"])
    report = {
        "threshold_mm3": THRESHOLD_MM3,
        "shape_count": len(names),
        "bbox_overlap_pairs_checked": checked,
        "flagged_count": len(flagged),
        "error_count": len(errors),
        "passed": not flagged and not errors,
        "flagged": flagged,
        "errors": errors,
    }
    out = ROOT / "static_collision_report.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
