"""Bonus automated QC audit tool for Day 22 OMS & Pose 17 exports.

Runs purely on Python stdlib + oms_lab + optional Pillow (all included in
requirements.txt) so it can be reproduced cleanly inside the lab `.venv`.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from oms_lab.match import match_boxes
from oms_lab.normalize import load_manifest_by_name, normalize_xml
from oms_lab.schema import load_json

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None


# (even_id_image_right, odd_id_image_left, joint_name)
SYMMETRIC_KEYPOINT_PAIRS = (
    (2, 3, "eye"),
    (4, 5, "ear"),
    (6, 7, "shoulder"),
    (8, 9, "elbow"),
    (10, 11, "wrist"),
    (12, 13, "hip"),
    (14, 15, "knee"),
    (16, 17, "ankle"),
)


def _load_xml_dir(folder: Path, manifest: dict[str, dict]) -> tuple[list[dict], list[dict]]:
    oms_path = folder / "oms.xml"
    pose_path = folder / "pose.xml"
    boxes: list[dict] = []
    poses: list[dict] = []
    if oms_path.is_file():
        boxes = normalize_xml(oms_path, manifest)["boxes"]
    if pose_path.is_file():
        poses = normalize_xml(pose_path, manifest)["poses"]
    return boxes, poses


def check_pose_image_side_parity(
    poses: list[dict],
    images_by_uid: dict[str, dict],
    *,
    tol_px: float = 12.0,
) -> list[dict]:
    """Flag skeletons whose even (image-right) keypoint sits significantly left of odd (image-left)."""
    findings: list[dict] = []
    for pose in poses:
        pts = {pt["id"]: pt for pt in pose["points"]}
        s_r = pts.get(6)
        s_l = pts.get(7)
        # Only audit image-side parity reliably when torso is not strongly rotated/inverted
        torso_facing_front = (
            s_r is not None
            and s_l is not None
            and s_r["state"] != "outside"
            and s_l["state"] != "outside"
            and s_r["x"] is not None
            and s_l["x"] is not None
            and float(s_r["x"]) >= float(s_l["x"]) - tol_px
        )
        swapped = []
        for even_id, odd_id, name in SYMMETRIC_KEYPOINT_PAIRS:
            p_r = pts.get(even_id)
            p_l = pts.get(odd_id)
            if not p_r or not p_l:
                continue
            if p_r["state"] == "outside" or p_l["state"] == "outside":
                continue
            if p_r["x"] is None or p_l["x"] is None:
                continue
            dx = float(p_r["x"]) - float(p_l["x"])
            # Crossed arms/wrists can legitimately cross when leaning sideways; flag core axis pairs unconditionally and knees/ankles when front-facing
            if dx < -tol_px and (even_id in {2, 4, 6, 12} or (torso_facing_front and even_id in {14, 16})):
                swapped.append({
                    "pair": f"{even_id}/{odd_id} ({name})",
                    "x_image_right": float(p_r["x"]),
                    "x_image_left": float(p_l["x"]),
                    "dx": round(dx, 2),
                })
        if swapped:
            findings.append({
                "check": "POSE_PARITY_SWAP",
                "file_name": images_by_uid.get(pose["image_uid"], {}).get("file_name", pose["image_uid"]),
                "seat": pose.get("seat"),
                "pose_uid": pose["annotation_uid"],
                "swapped_pairs": swapped,
            })
    return findings


def check_pose_box_containment(
    boxes: list[dict],
    poses: list[dict],
    images_by_uid: dict[str, dict],
    *,
    margin_px: float = 15.0,
    min_inside_ratio: float = 0.75,
) -> dict:
    """Verify pose coverage on pose_required images and spatial fit inside linked person boxes."""
    person_by_key: dict[tuple[str, str], dict] = {}
    for box in boxes:
        if box["label"] == "person" and box.get("seat"):
            person_by_key[(box["image_uid"], box["seat"])] = box

    pose_keys = {(pose["image_uid"], pose.get("seat")) for pose in poses}
    missing_pose_links: list[dict] = []
    for (image_uid, seat), box in sorted(person_by_key.items()):
        info = images_by_uid.get(image_uid, {})
        if info.get("pose_required") is True and (image_uid, seat) not in pose_keys:
            missing_pose_links.append({
                "check": "MISSING_POSE_FOR_PERSON",
                "file_name": info.get("file_name", image_uid),
                "seat": seat,
                "box_uid": box["annotation_uid"],
            })

    containment_warnings: list[dict] = []
    for pose in poses:
        key = (pose["image_uid"], pose.get("seat"))
        box = person_by_key.get(key)
        info = images_by_uid.get(pose["image_uid"], {})
        if box is None:
            containment_warnings.append({
                "check": "ORPHAN_POSE",
                "file_name": info.get("file_name", pose["image_uid"]),
                "seat": pose.get("seat"),
                "pose_uid": pose["annotation_uid"],
            })
            continue
        x1, y1, x2, y2 = box["bbox"]
        active = [pt for pt in pose["points"] if pt["state"] != "outside" and pt["x"] is not None]
        if not active:
            continue
        inside = sum(
            1
            for pt in active
            if (x1 - margin_px) <= float(pt["x"]) <= (x2 + margin_px)
            and (y1 - margin_px) <= float(pt["y"]) <= (y2 + margin_px)
        )
        ratio = inside / len(active)
        if ratio < min_inside_ratio:
            containment_warnings.append({
                "check": "POSE_OUTSIDE_BOX",
                "file_name": info.get("file_name", pose["image_uid"]),
                "seat": pose.get("seat"),
                "pose_uid": pose["annotation_uid"],
                "inside_ratio": round(ratio, 3),
                "inside_count": inside,
                "active_count": len(active),
            })
    return {
        "missing_pose_links": missing_pose_links,
        "containment_warnings": containment_warnings,
    }


def compute_before_after_diff(
    before_boxes: list[dict],
    after_boxes: list[dict],
    before_poses: list[dict],
    after_poses: list[dict],
    images_by_uid: dict[str, dict],
) -> dict:
    """Quantify box & pose adjudication changes between two exports."""
    by_img_before: dict[str, list[dict]] = {}
    by_img_after: dict[str, list[dict]] = {}
    for b in before_boxes:
        by_img_before.setdefault(b["image_uid"], []).append(b)
    for b in after_boxes:
        by_img_after.setdefault(b["image_uid"], []).append(b)

    matched = 0
    same_label = 0
    same_seat = 0
    same_age = 0
    age_total = 0
    ious: list[float] = []
    added = 0
    removed = 0
    changed_images: list[dict] = []

    for image_uid, info in sorted(images_by_uid.items(), key=lambda kv: kv[1].get("file_name", "")):
        b_list = by_img_before.get(image_uid, [])
        a_list = by_img_after.get(image_uid, [])
        res = match_boxes(b_list, a_list, min_iou=0.5)
        matched += len(res["matches"])
        added += len(res["unmatched_pred"])
        removed += len(res["unmatched_gold"])
        img_changes = []
        for pair in res["matches"]:
            a_box = pair["pred"]
            b_box = pair["gold"]
            ious.append(pair["iou"])
            if a_box["label"] == b_box["label"]:
                same_label += 1
            else:
                img_changes.append(f"label:{b_box['label']}->{a_box['label']}")
            if a_box.get("seat") == b_box.get("seat"):
                same_seat += 1
            else:
                img_changes.append(f"seat:{b_box.get('seat')}->{a_box.get('seat')}")
            if a_box["label"] == "person" and b_box["label"] == "person":
                age_total += 1
                if a_box.get("age") == b_box.get("age"):
                    same_age += 1
                else:
                    img_changes.append(f"age:{b_box.get('age')}->{a_box.get('age')}")
                if a_box.get("belt") != b_box.get("belt"):
                    img_changes.append(f"belt:{b_box.get('belt')}->{a_box.get('belt')}")
                if a_box.get("can_review") != b_box.get("can_review"):
                    img_changes.append(f"can_review:{b_box.get('can_review')}->{a_box.get('can_review')}")
        if res["unmatched_pred"]:
            img_changes.append(f"+{len(res['unmatched_pred'])} box(es)")
        if res["unmatched_gold"]:
            img_changes.append(f"-{len(res['unmatched_gold'])} box(es)")
        if img_changes:
            changed_images.append({
                "file_name": info.get("file_name", image_uid),
                "changes": img_changes,
            })

    pose_by_key_before = {(p["image_uid"], p.get("seat")): p for p in before_poses}
    pose_by_key_after = {(p["image_uid"], p.get("seat")): p for p in after_poses}
    state_changes = 0
    coord_shifts: list[float] = []
    for key, a_pose in pose_by_key_after.items():
        b_pose = pose_by_key_before.get(key)
        if not b_pose:
            continue
        b_pts = {pt["id"]: pt for pt in b_pose["points"]}
        for pt in a_pose["points"]:
            b_pt = b_pts.get(pt["id"])
            if not b_pt:
                continue
            if pt["state"] != b_pt["state"]:
                state_changes += 1
            elif pt["state"] != "outside" and pt["x"] is not None and b_pt["x"] is not None:
                dist = ((float(pt["x"]) - float(b_pt["x"])) ** 2 + (float(pt["y"]) - float(b_pt["y"])) ** 2) ** 0.5
                coord_shifts.append(dist)

    return {
        "n_before_boxes": len(before_boxes),
        "n_after_boxes": len(after_boxes),
        "matched_boxes": matched,
        "added_boxes": added,
        "removed_boxes": removed,
        "mean_matched_iou": round(sum(ious) / len(ious), 4) if ious else None,
        "label_agreement": round(same_label / matched, 4) if matched else None,
        "seat_agreement": round(same_seat / matched, 4) if matched else None,
        "age_agreement": round(same_age / age_total, 4) if age_total else None,
        "changed_images": changed_images,
        "pose_state_changes": state_changes,
        "mean_pose_shift_px": round(sum(coord_shifts) / len(coord_shifts), 2) if coord_shifts else None,
    }


def check_low_light_seats(
    images_by_uid: dict[str, dict],
    seat_map: dict,
    images_dir: Path | None,
    *,
    dark_threshold: float = 15.0,
) -> list[dict]:
    """Flag dark S3/S5 seat bands that warrant brightness-boosted QC inspection."""
    if images_dir is None or not images_dir.is_dir() or Image is None:
        return []
    alerts: list[dict] = []
    bands = seat_map.get("bands_x_fraction", {})
    for info in sorted(images_by_uid.values(), key=lambda r: r.get("file_name", "")):
        fname = info.get("file_name", "")
        img_path = images_dir / fname
        if not img_path.is_file():
            continue
        with Image.open(img_path) as im:
            gray = im.convert("L")
            w, h = gray.size
            for seat in ("S3", "S5"):
                frac = bands.get(seat)
                if not frac:
                    continue
                x1 = int(frac[0] * w)
                x2 = int(frac[1] * w)
                # Inspect rear bench interior (lower two-thirds)
                crop = gray.crop((x1, int(0.3 * h), x2, h))
                hist = crop.histogram()
                pixels = sum(hist)
                mean_luma = sum(i * c for i, c in enumerate(hist)) / pixels if pixels else 255.0
                if mean_luma < dark_threshold:
                    alerts.append({
                        "file_name": fname,
                        "seat": seat,
                        "mean_luma": round(mean_luma, 1),
                    })
    return alerts


def run_audit(
    before_dir: Path,
    after_dir: Path,
    manifest_path: Path,
    seat_map_path: Path,
    out_dir: Path,
    images_dir: Path | None = None,
) -> dict:
    manifest = load_manifest_by_name(manifest_path)
    images_by_uid = {row["image_uid"]: row for row in manifest.values()}
    seat_map = load_json(seat_map_path)

    before_boxes, before_poses = _load_xml_dir(before_dir, manifest)
    after_boxes, after_poses = _load_xml_dir(after_dir, manifest)

    parity_issues = check_pose_image_side_parity(after_poses, images_by_uid)
    containment = check_pose_box_containment(after_boxes, after_poses, images_by_uid)
    diff_stats = compute_before_after_diff(before_boxes, after_boxes, before_poses, after_poses, images_by_uid)
    low_light = check_low_light_seats(images_by_uid, seat_map, images_dir)

    label_counts = Counter(b["label"] for b in after_boxes)
    summary = {
        "n_work_images": len(images_by_uid),
        "after_box_counts": dict(sorted(label_counts.items())),
        "n_after_poses": len(after_poses),
        "pose_parity_issues": parity_issues,
        "missing_pose_links": containment["missing_pose_links"],
        "containment_warnings": containment["containment_warnings"],
        "before_after_diff": diff_stats,
        "low_light_seat_alerts": low_light,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "audit_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# Bonus OMS & Pose QC Audit Report",
        "",
        f"- Work images: {summary['n_work_images']}",
        f"- Final boxes: {summary['after_box_counts']}",
        f"- Final poses: {summary['n_after_poses']}",
        f"- Pose parity swap alerts: {len(parity_issues)}",
        f"- Missing pose-to-person links: {len(containment['missing_pose_links'])}",
        f"- Pose containment warnings: {len(containment['containment_warnings'])}",
        f"- Low-light seat alerts: {len(low_light)}",
        "",
        "## Before vs After Diff",
        f"- Boxes: {diff_stats['n_before_boxes']} -> {diff_stats['n_after_boxes']} "
        f"(matched={diff_stats['matched_boxes']}, added={diff_stats['added_boxes']}, removed={diff_stats['removed_boxes']})",
        f"- Mean matched IoU: {diff_stats['mean_matched_iou']}",
        f"- Pose keypoint state changes: {diff_stats['pose_state_changes']}, mean shift: {diff_stats['mean_pose_shift_px']} px",
    ]
    if low_light:
        lines.append("")
        lines.append("## Low-Light Seat Regions (Recommended Gamma-Boost Review)")
        for item in low_light:
            lines.append(f"- `{item['file_name']}` ({item['seat']}): mean luma = {item['mean_luma']}")

    (out_dir / "audit_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bonus QC audit tool for Day 22 OMS & Pose 17.")
    parser.add_argument("--before", type=Path, required=True, help="Directory containing before/oms.xml and pose.xml")
    parser.add_argument("--after", type=Path, required=True, help="Directory containing after/oms.xml and pose.xml")
    parser.add_argument("--manifest", type=Path, required=True, help="Path to qc/pack_manifest.jsonl")
    parser.add_argument("--seat-map", type=Path, required=True, help="Path to config/seat_maps/zoe_rear.json")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for audit summary and markdown report")
    parser.add_argument("--images-dir", type=Path, default=None, help="Optional directory containing work JPEGs")
    args = parser.parse_args(argv)
    summary = run_audit(args.before, args.after, args.manifest, args.seat_map, args.out, args.images_dir)
    print(json.dumps({
        "after_box_counts": summary["after_box_counts"],
        "n_after_poses": summary["n_after_poses"],
        "pose_parity_issues": len(summary["pose_parity_issues"]),
        "missing_pose_links": len(summary["missing_pose_links"]),
        "containment_warnings": len(summary["containment_warnings"]),
        "low_light_alerts": len(summary["low_light_seat_alerts"]),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
