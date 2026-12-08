"""Unit tests for the bonus Day 22 OMS QC audit tool."""

from __future__ import annotations

from pathlib import Path

from src.oms_qc_audit import (
    check_pose_box_containment,
    check_pose_image_side_parity,
    compute_before_after_diff,
)


def _make_pose(uid: str, seat: str, *, swap_eyes: bool = False, shift_x: float = 0.0) -> dict:
    pts = [
        {"id": 1, "x": 250.0 + shift_x, "y": 150.0, "state": "visible"},
        {"id": 2, "x": 270.0 + shift_x, "y": 140.0, "state": "visible"},
        {"id": 3, "x": 230.0 + shift_x, "y": 140.0, "state": "visible"},
        {"id": 4, "x": 290.0 + shift_x, "y": 145.0, "state": "visible"},
        {"id": 5, "x": 210.0 + shift_x, "y": 145.0, "state": "visible"},
        {"id": 6, "x": 310.0 + shift_x, "y": 220.0, "state": "visible"},
        {"id": 7, "x": 190.0 + shift_x, "y": 220.0, "state": "visible"},
        {"id": 8, "x": 330.0 + shift_x, "y": 310.0, "state": "visible"},
        {"id": 9, "x": 170.0 + shift_x, "y": 310.0, "state": "visible"},
        {"id": 10, "x": 340.0 + shift_x, "y": 400.0, "state": "visible"},
        {"id": 11, "x": 160.0 + shift_x, "y": 400.0, "state": "visible"},
        {"id": 12, "x": 290.0 + shift_x, "y": 390.0, "state": "visible"},
        {"id": 13, "x": 210.0 + shift_x, "y": 390.0, "state": "visible"},
        {"id": 14, "x": 295.0 + shift_x, "y": 500.0, "state": "visible"},
        {"id": 15, "x": 205.0 + shift_x, "y": 500.0, "state": "visible"},
        {"id": 16, "x": 295.0 + shift_x, "y": 600.0, "state": "visible"},
        {"id": 17, "x": 205.0 + shift_x, "y": 600.0, "state": "visible"},
    ]
    if swap_eyes:
        pts[1]["x"], pts[2]["x"] = pts[2]["x"], pts[1]["x"]
    return {"image_uid": "img1", "annotation_uid": uid, "label": "person", "seat": seat, "points": pts}


def test_pose_parity_detects_swapped_eyes() -> None:
    images = {"img1": {"image_uid": "img1", "file_name": "d22_wa01.jpg", "pose_required": True}}
    clean = check_pose_image_side_parity([_make_pose("p1", "S3", swap_eyes=False)], images)
    assert clean == []

    swapped = check_pose_image_side_parity([_make_pose("p1", "S3", swap_eyes=True)], images)
    assert len(swapped) == 1
    assert swapped[0]["check"] == "POSE_PARITY_SWAP"
    assert any("2/3" in item["pair"] for item in swapped[0]["swapped_pairs"])


def test_pose_box_containment_flags_missing_and_shifted() -> None:
    images = {"img1": {"image_uid": "img1", "file_name": "d22_wa03.jpg", "pose_required": True}}
    boxes = [
        {"image_uid": "img1", "annotation_uid": "b1", "label": "person", "seat": "S3", "bbox": [140.0, 100.0, 360.0, 620.0]},
        {"image_uid": "img1", "annotation_uid": "b2", "label": "person", "seat": "S5", "bbox": [600.0, 100.0, 880.0, 620.0]},
    ]
    # Missing S5 pose & shifted S3 pose outside box
    res = check_pose_box_containment(boxes, [_make_pose("p1", "S3", shift_x=350.0)], images)
    assert len(res["missing_pose_links"]) == 1
    assert res["missing_pose_links"][0]["seat"] == "S5"
    assert len(res["containment_warnings"]) == 1
    assert res["containment_warnings"][0]["check"] == "POSE_OUTSIDE_BOX"


def test_before_after_diff_metrics() -> None:
    images = {"img1": {"image_uid": "img1", "file_name": "d22_wa15.jpg", "pose_required": False}}
    before = [
        {"image_uid": "img1", "annotation_uid": "b1", "label": "person", "seat": "S5",
         "age": "adult", "belt": "unknown", "can_review": False, "bbox": [600.0, 230.0, 814.0, 569.0]},
    ]
    after = [
        {"image_uid": "img1", "annotation_uid": "b1", "label": "person", "seat": "S5",
         "age": "child", "belt": "unknown", "can_review": True, "bbox": [600.0, 230.0, 814.0, 569.0]},
        {"image_uid": "img1", "annotation_uid": "b2", "label": "child_seat", "seat": "S5",
         "bbox": [551.0, 210.0, 824.0, 633.0]},
    ]
    diff = compute_before_after_diff(before, after, [], [], images)
    assert diff["matched_boxes"] == 1
    assert diff["added_boxes"] == 1
    assert diff["age_agreement"] == 0.0
    assert diff["changed_images"][0]["file_name"] == "d22_wa15.jpg"


def test_bonus_audit_passes_on_exports_after_when_present() -> None:
    repo = Path(__file__).resolve().parent.parent
    after_oms = repo / "exports/after/oms.xml"
    after_pose = repo / "exports/after/pose.xml"
    manifest_path = repo / "qc/pack_manifest.jsonl"
    if not (after_oms.is_file() and after_pose.is_file() and manifest_path.is_file()):
        return
    from oms_lab.normalize import load_manifest_by_name, normalize_xml
    manifest = load_manifest_by_name(manifest_path)
    images_by_uid = {row["image_uid"]: row for row in manifest.values()}
    boxes = normalize_xml(after_oms, manifest)["boxes"]
    poses = normalize_xml(after_pose, manifest)["poses"]
    containment = check_pose_box_containment(boxes, poses, images_by_uid)
    parity = check_pose_image_side_parity(poses, images_by_uid)
    assert parity == []
    assert containment["missing_pose_links"] == []
    assert containment["containment_warnings"] == []


def test_low_light_seats_detects_dark_and_ignores_bright(tmp_path: Path) -> None:
    from PIL import Image
    from src.oms_qc_audit import check_low_light_seats

    dark_im = Image.new("RGB", (100, 100), (8, 8, 8))
    dark_im.save(tmp_path / "d22_wa05.jpg")
    bright_im = Image.new("RGB", (100, 100), (140, 140, 140))
    bright_im.save(tmp_path / "d22_wa01.jpg")

    images = {
        "u1": {"image_uid": "u1", "file_name": "d22_wa05.jpg"},
        "u2": {"image_uid": "u2", "file_name": "d22_wa01.jpg"},
    }
    seat_map = {"bands_x_fraction": {"S3": [0.0, 0.35], "S5": [0.65, 1.0]}}
    alerts = check_low_light_seats(images, seat_map, tmp_path, dark_threshold=15.0)
    assert {(a["file_name"], a["seat"]) for a in alerts} == {("d22_wa05.jpg", "S3"), ("d22_wa05.jpg", "S5")}


def test_run_audit_end_to_end(tmp_path: Path) -> None:
    from src.oms_qc_audit import run_audit

    repo = Path(__file__).resolve().parent.parent
    manifest_path = repo / "qc/pack_manifest.jsonl"
    if not manifest_path.is_file():
        return
    summary = run_audit(
        repo / "exports/before",
        repo / "exports/after",
        manifest_path,
        repo / "config/seat_maps/zoe_rear.json",
        tmp_path,
    )
    assert summary["pose_parity_issues"] == []
    assert summary["missing_pose_links"] == []
    assert summary["containment_warnings"] == []
    assert (tmp_path / "audit_summary.json").is_file()
    assert (tmp_path / "audit_report.md").is_file()
