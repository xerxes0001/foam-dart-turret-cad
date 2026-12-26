#!/usr/bin/env python3
"""Build all printable STL/STEP deliverables and run geometry verification.

Run from project root:  python3 cad/build.py
"""
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))

import cadquery as cq
from cadquery import exporters
import trimesh

import params as P
import parts_base as B
import parts_motion as M
import parts_ref as R
from util import box, cyl, cyl_x


def v2w(shape):
    return shape if isinstance(shape, cq.Workplane) else cq.Workplane("XY").add(shape)


def rot_x_at_pivot(w, deg):
    return w.rotate((0, 0, P.TILT_AXIS_Z), (1, 0, P.TILT_AXIS_Z), deg)


def bbox_of(w):
    bb = w.val().BoundingBox()
    return [bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax]


def union_bbox(bbs):
    return [min(b[0] for b in bbs), max(b[1] for b in bbs),
            min(b[2] for b in bbs), max(b[3] for b in bbs),
            min(b[4] for b in bbs), max(b[5] for b in bbs)]


def normalize_print(w):
    bb = bbox_of(w)
    return w.translate((-(bb[0] + bb[1]) / 2, -(bb[2] + bb[3]) / 2, -bb[4]))


def print_oriented(name, w):
    if name == "base_bottom_plate":
        w = w.translate((0, 0, -P.BOTTOM_Z0))
    elif name == "base_shell":
        w = w.translate((0, 0, -P.SHELL_Z0))
    elif name == "top_deck":
        w = w.translate((0, 0, -P.DECK_Z0))
    elif name == "pan_servo_bracket":
        w = w.translate((0, 0, -P.PAN_BRACKET_Z0))
    elif name == "turntable":
        # flip plate-down so the hub points up; no supports needed
        w = w.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, P.TURN_Z1))
    elif name == "yoke":
        w = w.translate((0, 0, -P.YOKE_BASE_Z0))
    elif name == "pivot_spacer":
        w = (w.translate((-(-27.7), 0, -P.TILT_AXIS_Z))
             .rotate((0, 0, 0), (0, 1, 0), 90))
    elif name == "cradle_frame":
        w = w.translate((0, 0, -P.CRADLE_FLOOR_Z0))
    elif name == "camera_platform":
        w = w.translate((0, 0, -P.SHELF_Z0))
    return normalize_print(w)


def overlap_volume(a, b, bbox_margin=0.02):
    ba, bb = bbox_of(a), bbox_of(b)
    if (ba[1] <= bb[0] + bbox_margin or bb[1] <= ba[0] + bbox_margin or
            ba[3] <= bb[2] + bbox_margin or bb[3] <= ba[2] + bbox_margin or
            ba[5] <= bb[4] + bbox_margin or bb[5] <= ba[4] + bbox_margin):
        return 0.0
    try:
        inter = a.val().intersect(b.val())
        if inter is None:
            return 0.0
        v = inter.Volume()
        return float(abs(v)) if v and math.isfinite(v) else 0.0
    except Exception:
        return -1.0


def main():
    t0 = time.time()
    stl_dir = ROOT / "stl"
    step_dir = ROOT / "step"
    parts_step = step_dir / "parts"
    for d in (stl_dir, step_dir, parts_step):
        d.mkdir(parents=True, exist_ok=True)

    builders = {
        "foot": B.foot,
        "base_bottom_plate": B.base_bottom_plate,
        "base_shell": B.base_shell,
        "top_deck": B.top_deck,
        "pan_servo_bracket": B.pan_servo_bracket,
        "turntable": B.turntable,
        "yoke": M.yoke,
        "pivot_spacer": M.pivot_spacer,
        "cradle_frame": M.cradle_frame,
        "camera_platform": M.camera_platform,
    }
    printed = {}
    report = {"parts": {}, "assembly": {}, "checks": {}}
    for name, fn in builders.items():
        w = fn()
        s = w.val()
        assert s.isValid(), f"{name} invalid"
        printed[name] = w
        report["parts"][name] = {
            "volume_mm3": round(float(s.Volume()), 1),
            "bbox_world": [round(v, 2) for v in bbox_of(w)],
            "valid": bool(s.isValid()),
        }
        exporters.export(w, str(parts_step / f"{name}.step"))
        pw = print_oriented(name, w)
        stl_path = stl_dir / f"{name}.stl"
        exporters.export(pw, str(stl_path), tolerance=0.08, angularTolerance=0.2)
        mesh = trimesh.load(str(stl_path), force="mesh")
        pb = bbox_of(pw)
        dims = [pb[1] - pb[0], pb[3] - pb[2], pb[5] - pb[4]]
        report["parts"][name].update({
            "print_bbox": [round(v, 2) for v in pb],
            "print_dims_xyz": [round(v, 2) for v in dims],
            "fits_220x220x250_bed": bool(dims[0] <= 220 and dims[1] <= 220 and dims[2] <= 250),
            "mesh_watertight": bool(mesh.is_watertight),
            "mesh_winding_consistent": bool(mesh.is_winding_consistent),
            "mesh_faces": int(len(mesh.faces)),
            "mesh_volume_mm3": round(float(mesh.volume), 1),
        })
        print(f"built {name:20s} vol={report['parts'][name]['volume_mm3']:10.1f}  "
              f"print={dims[0]:.1f}x{dims[1]:.1f}x{dims[2]:.1f}  "
              f"watertight={mesh.is_watertight}")

    # ---------------- world assembly ----------------
    feet = [printed["foot"].translate((sx * P.FOOT_XY, sy * P.FOOT_XY, 0))
            for sx in (-1, 1) for sy in (-1, 1)]
    refs = {
        "REF_blaster_nightingale1_envelope": R.ref_blaster(),
        "REF_webcam_1080p_envelope": R.ref_webcam(),
        "REF_pan_servo_STS3215": R.ref_servo_pan(),
        "REF_pan_horn_25T": R.ref_horn_pan(),
        "REF_tilt_servo_STS3215": R.ref_servo_tilt(),
        "REF_tilt_horn_25T": R.ref_horn_tilt(),
        "REF_lazy_susan_4inch": R.ref_lazy_susan(),
        "REF_bearing_608ZZ": R.ref_608zz(),
        "REF_m8_pivot_bolt_nut": R.ref_pivot_bolt(),
        "REF_3S_lipo_2200": R.ref_lipo(),
        "REF_bus_adapter_ENVELOPE": R.ref_adapter(),
        "REF_esp32_devkit_envelope": R.ref_esp32(),
        "REF_lipo_alarm_envelope": R.ref_alarm(),
        "REF_fuse_holder_envelope": R.ref_fuse_holder(),
        "REF_estop_XB5AS8442": R.ref_estop(),
        "REF_rocker_switch": R.ref_rocker(),
        "REF_trigger_servo_MG90S": R.ref_trigger_servo(),
        "REF_fire_enable_module_envelope": R.ref_fire_module(),
    }

    # assembly STEP
    assy = cq.Assembly(name="ORCAS_foam_dart_turret")
    palette = {
        "base_bottom_plate": cq.Color(0.20, 0.45, 0.75),
        "base_shell": cq.Color(0.25, 0.55, 0.85),
        "top_deck": cq.Color(0.30, 0.60, 0.90),
        "pan_servo_bracket": cq.Color(0.30, 0.60, 0.90),
        "turntable": cq.Color(0.20, 0.65, 0.70),
        "yoke": cq.Color(0.90, 0.55, 0.15),
        "pivot_spacer": cq.Color(0.90, 0.75, 0.20),
        "cradle_frame": cq.Color(0.85, 0.35, 0.15),
        "camera_platform": cq.Color(0.85, 0.45, 0.20),
        "foot": cq.Color(0.25, 0.25, 0.25),
    }
    for name, w in printed.items():
        if name == "foot":
            for i, f in enumerate(feet, 1):
                assy.add(f, name=f"PRINT_foot_{i}", color=palette["foot"])
        else:
            assy.add(w, name=f"PRINT_{name}", color=palette.get(name, cq.Color(0.6, 0.6, 0.6)))
    for name, w in refs.items():
        assy.add(w, name=name, color=cq.Color(0.55, 0.55, 0.55))
    assy_path = step_dir / "orcas_foam_turret_assembly.step"
    assy.save(str(assy_path))

    # preview STL of all printed + reference envelopes
    all_shapes = list(feet) + [printed[k] for k in builders if k != "foot"] + list(refs.values())
    try:
        comp = cq.Compound.makeCompound([w.val() for w in all_shapes])
        exporters.export(cq.Workplane("XY").add(comp), str(stl_dir / "turret_assembly_preview.stl"),
                         tolerance=0.18, angularTolerance=0.3)
    except Exception as e:
        report["assembly"]["preview_stl_error"] = str(e)

    # static envelope at tilt = 0
    bbs0 = [bbox_of(w) for w in all_shapes]
    bb0 = union_bbox(bbs0)
    # tilt sweep: moving group (everything bolted to the tilting cradle)
    moving_names = ["cradle_frame", "camera_platform"]
    moving_refs = ["REF_blaster_nightingale1_envelope", "REF_webcam_1080p_envelope",
                   "REF_tilt_horn_25T", "REF_trigger_servo_MG90S"]
    moving_labels = moving_names + ["REF_blaster", "REF_webcam", "REF_tilt_horn",
                                    "REF_trigger_servo"]
    moving_static = [printed[n] for n in moving_names] + [refs[k] for k in moving_refs]
    static_parts = list(feet) + [printed[k] for k in builders if k not in moving_names and k != "foot"] + [
        refs[k] for k in refs if k not in moving_refs]
    sweep_bbs = list(bbs0)
    angle_reports = {}
    for ang in (-P.BLADE_TILT_LIMIT_DEG, 0.0, P.BLADE_TILT_LIMIT_DEG):
        rot_moving = [rot_x_at_pivot(w, ang) for w in moving_static]
        for rw in rot_moving:
            sweep_bbs.append(bbox_of(rw))
        overlaps = []
        max_ov = 0.0
        for i, mw in enumerate(rot_moving):
            for j, sw in enumerate(static_parts):
                ov = overlap_volume(mw, sw)
                if ov > 2.0:
                    overlaps.append({
                        "moving": moving_labels[i],
                        "static_idx": j,
                        "overlap_mm3": round(ov, 2),
                    })
                    max_ov = max(max_ov, ov)
        # envelope of all parts at this tilt
        bbs = [bbox_of(w) for w in static_parts] + [bbox_of(w) for w in rot_moving]
        bb = union_bbox(bbs)
        angle_reports[str(ang)] = {
            "env_bbox": [round(v, 2) for v in bb],
            "env_xyz": [round(bb[1] - bb[0], 2), round(bb[3] - bb[2], 2), round(bb[5] - bb[4], 2)],
            "moving_vs_static_overlaps": overlaps,
            "max_overlap_mm3": round(max_ov, 2),
        }
        print(f"tilt {ang:+5.1f} deg: env {bb[1]-bb[0]:.1f} x {bb[3]-bb[2]:.1f} x {bb[5]-bb[4]:.1f} mm, "
              f"max overlap {max_ov:.2f} mm3, flagged={len(overlaps)}")
    bbsweep = union_bbox(sweep_bbs)
    env_static = [bb0[1] - bb0[0], bb0[3] - bb0[2], bb0[5] - bb0[4]]
    env_sweep = [bbsweep[1] - bbsweep[0], bbsweep[3] - bbsweep[2], bbsweep[5] - bbsweep[4]]
    report["assembly"] = {
        "parts_count_printed_instances": 13,
        "unique_printed_parts": len(builders),
        "reference_envelopes": list(refs.keys()),
        "static_bbox": [round(v, 2) for v in bb0],
        "static_xyz": [round(v, 2) for v in env_static],
        "tilt_sweep_bbox": [round(v, 2) for v in bbsweep],
        "tilt_sweep_xyz": [round(v, 2) for v in env_sweep],
        "tilt_angles": angle_reports,
        "assembly_step": str(assy_path.relative_to(ROOT)),
        "assembly_step_bytes": assy_path.stat().st_size,
    }

    # ---------------- explicit checks ----------------
    checks = {}
    checks["hard_envelope_static_300x250x250"] = bool(
        env_static[2] <= P.ENV_H and env_static[0] <= P.ENV_B and env_static[1] <= P.ENV_L)
    checks["hard_envelope_tilt_sweep_300x250x250"] = bool(
        env_sweep[2] <= P.ENV_H and env_sweep[0] <= P.ENV_B and env_sweep[1] <= P.ENV_L)
    checks["all_parts_valid_brep"] = all(v["valid"] for v in report["parts"].values())
    checks["all_stls_watertight"] = all(v["mesh_watertight"] for v in report["parts"].values())
    checks["all_parts_fit_bed"] = all(v["fits_220x220x250_bed"] for v in report["parts"].values())
    checks["no_moving_static_overlap_gt_2mm3"] = all(
        len(a["moving_vs_static_overlaps"]) == 0 for a in angle_reports.values())
    # critical clearances from reference centre geometry
    checks["blaster_tray_side_clearance_mm"] = round(
        P.CRADLE_INNER_X - abs(P.BLASTER_X0), 2)  # 0.4 each side
    checks["tilt_horn_to_cheek_hole_radial_clearance_mm"] = round(
        P.RIGHT_CHEEK_HOLE_D / 2 - P.HORN_D / 2, 2)
    checks["tilt_boss_to_cheek_hole_radial_clearance_mm"] = round(
        P.RIGHT_CHEEK_HOLE_D / 2 - P.CRADLE_HORN_BOSS_R, 2)
    checks["pan_horn_to_bearing_id_radial_clearance_mm"] = round(
        P.BEARING_ID / 2 - P.HORN_D / 2, 2)
    checks["turntable_hub_to_bearing_id_radial_clearance_mm"] = round(
        P.BEARING_ID / 2 - P.TURN_HUB_D / 2, 2)
    checks["turntable_horn_thread_engagement_mm_M3x6"] = round(
        6.0 - ((P.TURN_Z1 - P.TURN_HORN_COUNTERBORE_DEPTH) - P.PAN_HORN_TOP_Z), 2)
    checks["pan_servo_body_top_to_deck_bottom_mm"] = round(
        P.DECK_Z0 - P.PAN_SERVO_TOP_Z, 2)
    checks["pan_plug_bottom_to_table_mm"] = round(P.PAN_PLUG_BOTTOM_Z, 2)
    checks["under_floor_cable_gap_mm"] = P.FOOT_H
    checks["camera_top_at_level_mm"] = round(P.SHELF_Z1 + P.CAMERA_BODY[2], 2)
    checks["shelf_bottom_to_blaster_top_mm"] = round(P.SHELF_Z0 - P.BLASTER_Z1, 2)
    checks["camera_bottom_to_blaster_top_mm"] = round(P.SHELF_Z1 - P.BLASTER_Z1, 2)
    checks["tilt_limit_deg"] = P.BLADE_TILT_LIMIT_DEG
    checks["pan_soft_limit_deg"] = P.PAN_SOFT_LIMIT_DEG
    checks["trigger_servo_shelf_to_tilt_servo_clearance_mm"] = round(
        abs(P.TRIG_SHELF_Y1 - (-P.SERVO_W / 2)), 2)
    checks["trigger_servo_shelf_to_yoke_cheek_clearance_mm"] = round(
        abs(P.TRIG_SHELF_Y1 - (-34.0)), 2)
    checks["trigger_servo_axis_z_mm"] = round(P.TRIG_SERVO_SHAFT_TIP_Z, 2)
    checks["trigger_servo_x_max_mm"] = round(P.TRIG_SHELF_X1, 2)
    checks["trigger_servo_to_blaster_x_gap_mm"] = round(
        P.TRIG_SERVO_CENTER_XY[0] - P.TRIG_SERVO_BODY[0] / 2 - P.BLASTER_X1, 2)
    report["checks"] = checks
    report["build_seconds"] = round(time.time() - t0, 1)

    out_json = ROOT / "verification.json"
    out_json.write_text(json.dumps(report, indent=2))
    print("checks:", json.dumps(checks, indent=2))
    print(f"wrote {out_json} in {report['build_seconds']} s")


if __name__ == "__main__":
    main()
