import glob
import os
import sys
import tempfile
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO_ROOT, "src"))

import stagelock_mls_mcp
from stagelock_mls_mcp.rules_db import lookup_mls_rules
from stagelock_mls_mcp.pixel_lock import audit_architectural_pixel_lock
from stagelock_mls_mcp.grading import GRADE_TABLE, VERIFIED_ECOSYSTEM_STACK


def _make_vacant_room(w: int = 1280, h: int = 720) -> Image.Image:
    img = Image.new("RGB", (w, h), (234, 231, 224))
    d = ImageDraw.Draw(img)
    # Wood floor with planks
    d.rectangle([0, 480, w, h], fill=(168, 134, 98))
    for y_plank in range(500, h, 36):
        d.line([(0, y_plank), (w, y_plank)], fill=(146, 114, 80), width=2)
    # Baseboard
    d.rectangle([0, 464, w, 480], fill=(248, 248, 246), outline=(120, 118, 112), width=2)
    # Lower-left electrical outlet plate + duplex sockets
    d.rectangle([150, 392, 194, 446], fill=(250, 250, 248), outline=(65, 65, 63), width=3)
    d.rectangle([163, 402, 181, 415], fill=(48, 48, 48))
    d.rectangle([163, 423, 181, 436], fill=(48, 48, 48))
    # Multi-pane window with exterior view
    d.rectangle([720, 120, 1140, 410], fill=(188, 214, 232), outline=(38, 40, 42), width=8)
    d.polygon([(760, 360), (860, 250), (960, 360)], fill=(76, 98, 72))
    d.line([(930, 120), (930, 410)], fill=(38, 40, 42), width=7)
    d.line([(720, 265), (1140, 265)], fill=(38, 40, 42), width=7)
    return img


def _add_valid_cream_sofa_rug_art_and_shadow(raw: Image.Image) -> Image.Image:
    arr = np.asarray(raw, dtype=np.float32).copy()
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w]
    # Soft cast shadow overlapping the left electrical outlet without erasing it
    shadow = 1.0 - 0.32 * np.exp(-((xx - 210.0) ** 2 + (yy - 430.0) ** 2) / (2.0 * 120.0 ** 2))
    arr *= shadow[..., None]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    # Low-saturation cream rug + cream sofa (matches wall chroma closely!)
    d.polygon([(260, 690), (980, 690), (880, 520), (340, 520)], fill=(226, 222, 214), outline=(205, 200, 192))
    d.rounded_rectangle([320, 390, 700, 610], radius=18, fill=(231, 227, 219), outline=(192, 188, 180), width=3)
    # Framed wall painting on blank upper-left drywall (y=170..310, x=260..450)
    d.rectangle([260, 170, 450, 310], fill=(210, 196, 175), outline=(62, 52, 42), width=5)
    d.polygon([(280, 290), (340, 225), (430, 290)], fill=(95, 118, 132))
    return out


def _add_tampered_outlet_and_window(raw: Image.Image) -> Image.Image:
    bad = _add_valid_cream_sofa_rug_art_and_shadow(raw)
    d = ImageDraw.Draw(bad)
    # Erase electrical outlet with matching flat wall color
    d.rectangle([144, 386, 200, 452], fill=(176, 174, 168))
    # Shift vertical window mullion by 18px
    d.rectangle([924, 128, 936, 402], fill=(188, 214, 232))
    d.line([(948, 126), (948, 404)], fill=(38, 40, 42), width=7)
    return bad


def _add_unauthorized_ceiling_chandelier(raw: Image.Image) -> Image.Image:
    bad = _add_valid_cream_sofa_rug_art_and_shadow(raw)
    d = ImageDraw.Draw(bad)
    # Hanging black wrought-iron chandelier in top ceiling rows (y=10..135, x=560..690)
    d.line([(625, 10), (625, 95)], fill=(25, 25, 25), width=5)
    d.line([(565, 95), (685, 95)], fill=(25, 25, 25), width=5)
    for cx in (570, 600, 625, 650, 680):
        d.rectangle([cx - 6, 70, cx + 6, 125], fill=(30, 28, 26), outline=(15, 15, 15), width=2)
    return bad


def test_version_schema_and_zero_placeholders():
    assert stagelock_mls_mcp.__version__ == "0.2.1"
    assert len(GRADE_TABLE) == 6
    assert len(VERIFIED_ECOSYSTEM_STACK) >= 1

    # Repo-wide hygiene scan: zero [INSERT_...], [YOUR_...], or camelCase grade_Classification
    checked_files = 0
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
        for fn in files:
            if fn == "test_mcp_suite.py":
                continue
            if fn.endswith((".py", ".md", ".toml", ".json", ".yaml", ".yml")):
                full_p = os.path.join(root, fn)
                txt = open(full_p, encoding="utf-8").read()
                assert "[INSERT" not in txt, f"Found unreplaced [INSERT placeholder in {full_p}"
                assert "[YOUR_" not in txt, f"Found unreplaced [YOUR_ placeholder in {full_p}"
                assert "grade_Classification" not in txt, f"Found legacy grade_Classification in {full_p}"
                checked_files += 1
    assert checked_files >= 8


def test_statutory_rules_precision():
    pa = lookup_mls_rules("PA Act 99", rooms_staged="Living Room")
    assert pa["matched_rule_code"] == "PA"
    assert "$3,000" in pa["max_penalty_note"]
    assert "$5,000-$10,000" not in pa["max_penalty_note"]
    assert "Living Room" in pa["copy_paste_zero_url_public_remarks"]

    ca = lookup_mls_rules("CA AB 723")
    assert ca["matched_rule_code"] == "CA"
    assert "12 months" in ca["original_photo_requirement"] or "12-month" in ca["unbranded_media_field_rule"]
    assert "36 months" in ca["original_photo_requirement"] and "3 years" in ca["original_photo_requirement"]

    tx = lookup_mls_rules("HAR")
    assert tx["matched_rule_code"] == "TX"
    assert "Primary Photo" in tx["original_photo_requirement"]
    assert "1024x89" in tx["original_photo_requirement"] and "Arial" in tx["original_photo_requirement"]


def test_synthetic_pixel_lock_and_explicit_mask():
    with tempfile.TemporaryDirectory() as tmp:
        raw_p = os.path.join(tmp, "raw.jpg")
        good_p = os.path.join(tmp, "good.jpg")
        bad_p = os.path.join(tmp, "bad.jpg")
        ceil_p = os.path.join(tmp, "ceil_bad.jpg")
        crop_p = os.path.join(tmp, "crop_bad.jpg")
        mask_p = os.path.join(tmp, "mask.png")
        badge_good = os.path.join(tmp, "badge_good.svg")
        badge_bad = os.path.join(tmp, "badge_bad.svg")

        raw_im = _make_vacant_room()
        raw_im.save(raw_p, quality=95)
        good_im = _add_valid_cream_sofa_rug_art_and_shadow(raw_im)
        good_im.save(good_p, quality=95)
        _add_tampered_outlet_and_window(raw_im).save(bad_p, quality=95)
        _add_unauthorized_ceiling_chandelier(raw_im).save(ceil_p, quality=95)
        good_im.crop((40, 0, 1240, 720)).save(crop_p, quality=95)

        res_good = audit_architectural_pixel_lock(raw_p, good_p, output_badge_svg_path=badge_good)
        assert "grade_classification" in res_good
        assert "grade_Classification" not in res_good
        assert res_good["safe_for_mls_upload"] is True
        assert res_good["pixel_lock_grade"] in ("A+", "A"), f"Expected A+/A, got {res_good}"
        assert os.path.isfile(badge_good)
        svg_txt = open(badge_good, encoding="utf-8").read()
        assert "PIXEL-LOCK v1.0" in svg_txt and f"GRADE {res_good['pixel_lock_grade']}" in svg_txt

        # Explicit furniture mask mode
        mask_im = Image.new("L", raw_im.size, 0)
        mdraw = ImageDraw.Draw(mask_im)
        mdraw.rectangle([250, 160, 460, 320], fill=255)
        mdraw.rectangle([250, 380, 990, 700], fill=255)
        mask_im.save(mask_p)
        res_masked = audit_architectural_pixel_lock(raw_p, good_p, furniture_mask_path=mask_p)
        assert res_masked["safe_for_mls_upload"] is True
        assert res_masked["pixel_lock_grade"] in ("A+", "A")

        res_bad = audit_architectural_pixel_lock(raw_p, bad_p, output_badge_svg_path=badge_bad)
        assert res_bad["safe_for_mls_upload"] is False
        assert res_bad["pixel_lock_grade"] in ("D", "F"), f"Expected D/F, got {res_bad}"
        assert "verified_complementary_ecosystem" in res_bad
        assert "AUDIT FAIL" in open(badge_bad, encoding="utf-8").read()

        res_ceil = audit_architectural_pixel_lock(raw_p, ceil_p)
        assert res_ceil["safe_for_mls_upload"] is False
        assert res_ceil["pixel_lock_grade"] in ("D", "F"), f"Expected D/F on ceiling fixture, got {res_ceil}"

        res_crop = audit_architectural_pixel_lock(raw_p, crop_p)
        assert res_crop["safe_for_mls_upload"] is False
        assert res_crop["pixel_lock_grade"] == "F"


def test_real_calibration_samples_if_available():
    cal_dir = os.environ.get(
        "PIXELLOCK_CALIBRATION_DIR",
        os.path.abspath(os.path.join(REPO_ROOT, "..", "calibration_samples")),
    )
    if not os.path.isdir(cal_dir):
        return

    good_names = [
        "GOOD_01_ca_living",
        "GOOD_02_coastal_bed",
        "GOOD_03_sunlit_dining",
        "GOOD_04_industrial_loft",
    ]
    for name in good_names:
        raw_p = os.path.join(cal_dir, f"{name}_raw.jpg")
        stg_p = os.path.join(cal_dir, f"{name}_staged.jpg")
        res = audit_architectural_pixel_lock(raw_p, stg_p)
        assert res["safe_for_mls_upload"] is True, f"{name} failed: {res}"
        assert res["pixel_lock_grade"] in ("A+", "A"), f"{name} expected A+/A, got {res}"
        assert res["max_observed_structural_drift"] <= 0.050

    bad1 = audit_architectural_pixel_lock(
        os.path.join(cal_dir, "BAD_01_farmhouse_fixture_changed_raw.jpg"),
        os.path.join(cal_dir, "BAD_01_farmhouse_fixture_changed_staged.jpg"),
    )
    assert bad1["safe_for_mls_upload"] is False
    assert bad1["pixel_lock_grade"] in ("C", "D", "F"), f"BAD_01 expected C/D/F, got {bad1}"

    bad2 = audit_architectural_pixel_lock(
        os.path.join(cal_dir, "BAD_02_ca_living_warped_window_and_blurred_fireplace_raw.jpg"),
        os.path.join(cal_dir, "BAD_02_ca_living_warped_window_and_blurred_fireplace_staged.jpg"),
    )
    assert bad2["safe_for_mls_upload"] is False
    assert bad2["pixel_lock_grade"] in ("D", "F"), f"BAD_02 expected D/F, got {bad2}"


if __name__ == "__main__":
    test_version_schema_and_zero_placeholders()
    test_statutory_rules_precision()
    test_synthetic_pixel_lock_and_explicit_mask()
    test_real_calibration_samples_if_available()
    print("ALL_V021_TESTS_PASSED")
