"""
100% Offline Pure-CPU Architectural Pixel-Lock Verifier (PixelLock-Spec-v1.0, Engine v0.2.1).
Outputs deterministic Grade A+ to F score, offending tile coordinates, optional SVG badge,
and MLS-compliant remediation pathways using pure NumPy + Pillow.
"""

import hashlib
import os
from typing import Dict, Any, List, Optional, Tuple
import numpy as np
from PIL import Image

from .grading import compute_pixel_lock_grade, render_attestation_badge_svg, VERIFIED_ECOSYSTEM_STACK


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _box_blur_2d(arr: np.ndarray, radius: int) -> np.ndarray:
    if radius <= 0:
        return arr
    k = 2 * radius + 1
    pad_y = np.pad(arr, ((radius, radius), (0, 0)), mode="edge")
    cs_y = np.cumsum(np.pad(pad_y, ((1, 0), (0, 0)), mode="constant"), axis=0)
    blur_y = (cs_y[k:, :] - cs_y[:-k, :]) / float(k)

    pad_x = np.pad(blur_y, ((0, 0), (radius, radius)), mode="edge")
    cs_x = np.cumsum(np.pad(pad_x, ((0, 0), (1, 0)), mode="constant"), axis=1)
    return (cs_x[:, k:] - cs_x[:, :-k]) / float(k)


def _box_blur_rgb(rgb: np.ndarray, radius: int) -> np.ndarray:
    return np.stack([_box_blur_2d(rgb[..., c], radius) for c in range(3)], axis=-1)


def _sobel_mag(lum: np.ndarray) -> np.ndarray:
    p = np.pad(lum, 1, mode="edge")
    gx = (
        -1.0 * p[:-2, :-2] + 1.0 * p[:-2, 2:]
        - 2.0 * p[1:-1, :-2] + 2.0 * p[1:-1, 2:]
        - 1.0 * p[2:, :-2] + 1.0 * p[2:, 2:]
    )
    gy = (
        -1.0 * p[:-2, :-2] - 2.0 * p[:-2, 1:-1] - 1.0 * p[:-2, 2:]
        + 1.0 * p[2:, :-2] + 2.0 * p[2:, 1:-1] + 1.0 * p[2:, 2:]
    )
    return np.hypot(gx, gy)


def _connected_components_2d(mask: np.ndarray) -> List[List[Tuple[int, int]]]:
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=bool)
    comps: List[List[Tuple[int, int]]] = []
    for r in range(h):
        for c in range(w):
            if mask[r, c] and not visited[r, c]:
                queue = [(r, c)]
                visited[r, c] = True
                cells: List[Tuple[int, int]] = []
                while queue:
                    cr, cc = queue.pop()
                    cells.append((cr, cc))
                    for dr in (-1, 0, 1):
                        for dc in (-1, 0, 1):
                            if dr == 0 and dc == 0:
                                continue
                            nr, nc = cr + dr, cc + dc
                            if 0 <= nr < h and 0 <= nc < w and mask[nr, nc] and not visited[nr, nc]:
                                visited[nr, nc] = True
                                queue.append((nr, nc))
                comps.append(cells)
    return comps


def _fit_4dof_registration(hp_raw: np.ndarray, hp_stg: np.ndarray) -> Tuple[float, float, float, float, bool]:
    """
    Fits minor isotropic framing alignment (x_s = ax*x_r + bx, y_s = ay*y_r + by) via Huber IRLS
    on upper & lateral architectural high-pass anchor patches. Strictly bounded to +/-4% scale
    and <=1.2% anisotropy so genuine aspect distortion or non-rigid AI warping is never masked.
    """
    h, w = hp_raw.shape
    patch_r = 16
    search_r = 26
    pts = []

    for cy in np.linspace(48, int(h * 0.68), 8).astype(int):
        for cx in np.linspace(48, w - 48, 12).astype(int):
            if cy > int(h * 0.50) and int(w * 0.22) < cx < int(w * 0.78):
                continue
            if cy - patch_r < 0 or cy + patch_r > h or cx - patch_r < 0 or cx + patch_r > w:
                continue
            pr = hp_raw[cy - patch_r:cy + patch_r, cx - patch_r:cx + patch_r]
            if float(np.std(pr)) < 0.022:
                continue
            pr_z = pr - float(np.mean(pr))
            pr_norm = float(np.linalg.norm(pr_z)) + 1e-8

            best_zn = -1.0
            best_dx, best_dy = 0, 0
            for dy in range(-search_r, search_r + 1, 2):
                yy0, yy1 = cy + dy - patch_r, cy + dy + patch_r
                if yy0 < 0 or yy1 > h:
                    continue
                for dx in range(-search_r, search_r + 1, 2):
                    xx0, xx1 = cx + dx - patch_r, cx + dx + patch_r
                    if xx0 < 0 or xx1 > w:
                        continue
                    ps = hp_stg[yy0:yy1, xx0:xx1]
                    ps_z = ps - float(np.mean(ps))
                    zn = float(np.sum(pr_z * ps_z)) / (pr_norm * (float(np.linalg.norm(ps_z)) + 1e-8))
                    if zn > best_zn:
                        best_zn = zn
                        best_dx, best_dy = dx, dy

            c_dx, c_dy = best_dx, best_dy
            for dy in range(c_dy - 1, c_dy + 2):
                yy0, yy1 = cy + dy - patch_r, cy + dy + patch_r
                if yy0 < 0 or yy1 > h:
                    continue
                for dx in range(c_dx - 1, c_dx + 2):
                    xx0, xx1 = cx + dx - patch_r, cx + dx + patch_r
                    if xx0 < 0 or xx1 > w:
                        continue
                    ps = hp_stg[yy0:yy1, xx0:xx1]
                    ps_z = ps - float(np.mean(ps))
                    zn = float(np.sum(pr_z * ps_z)) / (pr_norm * (float(np.linalg.norm(ps_z)) + 1e-8))
                    if zn > best_zn:
                        best_zn = zn
                        best_dx, best_dy = dx, dy

            if best_zn >= 0.72:
                pts.append((float(cx), float(cy), float(cx + best_dx), float(cy + best_dy), best_zn))

    if len(pts) < 8:
        return 1.0, 0.0, 1.0, 0.0, False

    arr = np.array(pts, dtype=np.float64)
    xr, yr, xs, ys, w0 = arr[:, 0], arr[:, 1], arr[:, 2], arr[:, 3], arr[:, 4]

    def _irls_1d(x: np.ndarray, y: np.ndarray, w_init: np.ndarray) -> Tuple[float, float, np.ndarray]:
        weights = w_init.copy()
        a, b = 1.0, 0.0
        for _ in range(8):
            mat = np.stack([x, np.ones_like(x)], axis=1)
            sol, _, _, _ = np.linalg.lstsq(mat * weights[:, None], y * weights, rcond=None)
            a, b = float(sol[0]), float(sol[1])
            res = np.abs(a * x + b - y)
            weights = w_init * np.where(res < 1.5, 1.0, 1.5 / (res + 1e-6))
        return a, b, (np.abs(a * x + b - y) < 2.2)

    ax, bx, in_x = _irls_1d(xr, xs, w0)
    ay, by, in_y = _irls_1d(yr, ys, w0)
    if int(np.sum(in_x & in_y)) < 8:
        return 1.0, 0.0, 1.0, 0.0, False
    if not (0.96 <= ax <= 1.04 and 0.96 <= ay <= 1.04 and abs(ax - ay) <= 0.012):
        return 1.0, 0.0, 1.0, 0.0, False

    nontrivial = (abs(ax - 1.0) > 0.0025 or abs(ay - 1.0) > 0.0025 or abs(bx) > 0.75 or abs(by) > 0.75)
    return ax, bx, ay, by, nontrivial


def _masked_best_zncc(tr: np.ndarray, ts_pad: np.ndarray, mask: np.ndarray, rad: int) -> float:
    th, tw = tr.shape
    if int(np.sum(mask)) < 48:
        return 1.0
    tr_m = tr[mask]
    trz = tr_m - float(np.mean(tr_m))
    trn = float(np.linalg.norm(trz))
    if trn < 1e-6:
        return 1.0
    best = -1.0
    for dy in range(0, 2 * rad + 1):
        for dx in range(0, 2 * rad + 1):
            sub = ts_pad[dy:dy + th, dx:dx + tw][mask]
            subz = sub - float(np.mean(sub))
            subn = float(np.linalg.norm(subz))
            zn = 0.0 if subn < 1e-6 else float(np.sum(trz * subz)) / (trn * subn)
            if zn > best:
                best = zn
    return best


def _infer_unmasked_exposed_architecture(
    work_h: int,
    work_w: int,
    valid_bounds: np.ndarray,
    hp_raw_illum: np.ndarray,
    hp_stg: np.ndarray,
    gmag_r: np.ndarray,
    macro_rgb_diff: np.ndarray,
    local_zncc: np.ndarray,
) -> np.ndarray:
    """
    Infers exposed architectural pixels when no explicit furniture_mask_path is supplied.
    Separates movable floor-anchored furnishings (including low-saturation cream sofas, light-gray
    rugs, oak dining sets, and floor plants) and framed artwork on blank flat drywall from
    permanent architectural structures (ceilings, windows, masonry fireplaces, outlets, vents).
    """
    sr_rows, sc_cols = 40, 64
    sh = max(2, work_h // sr_rows)
    sw = max(2, work_w // sc_cols)

    sub_changed = np.zeros((sr_rows, sc_cols), dtype=bool)
    sub_raw_hf = np.zeros((sr_rows, sc_cols), dtype=np.float32)
    sub_stg_hf = np.zeros((sr_rows, sc_cols), dtype=np.float32)
    sub_sr_frac = np.zeros((sr_rows, sc_cols), dtype=np.float32)

    for r in range(sr_rows):
        y0 = r * sh
        y1 = work_h if r == sr_rows - 1 else (r + 1) * sh
        for c in range(sc_cols):
            x0 = c * sw
            x1 = work_w if c == sc_cols - 1 else (c + 1) * sw

            rhf = float(np.sqrt(np.mean(hp_raw_illum[y0:y1, x0:x1] ** 2)))
            shf = float(np.sqrt(np.mean(hp_stg[y0:y1, x0:x1] ** 2)))
            srf = float(np.mean(gmag_r[y0:y1, x0:x1] > 0.12))
            md = float(np.mean(macro_rgb_diff[y0:y1, x0:x1]))
            lz = float(np.mean(local_zncc[y0:y1, x0:x1]))

            sub_raw_hf[r, c] = rhf
            sub_stg_hf[r, c] = shf
            sub_sr_frac[r, c] = srf

            is_soft_shadow = (lz > 0.76) and (md < 0.18)
            is_same_color_erasure = (md < 0.058) and (rhf > 0.017) and (shf < 0.46 * rhf)

            if r >= int(sr_rows * 0.20) and not is_soft_shadow and not is_same_color_erasure:
                if md > 0.065 or (r >= int(sr_rows * 0.45) and lz < 0.55 and shf >= 0.45 * rhf):
                    sub_changed[r, c] = True

    sub_closed = _box_blur_2d(sub_changed.astype(np.float32), 1) > 0.30
    sub_closed[:int(sr_rows * 0.18), :] = False

    comps = _connected_components_2d(sub_closed)
    sub_furn = np.zeros((sr_rows, sc_cols), dtype=bool)
    for cells in comps:
        max_r = max(r for r, _ in cells)
        min_r = min(r for r, _ in cells)
        area = len(cells)

        if max_r >= int(sr_rows * 0.70) and area >= 28:
            for r, c in cells:
                if r >= int(sr_rows * 0.20):
                    sub_furn[r, c] = True
        elif min_r >= int(sr_rows * 0.20) and max_r <= int(sr_rows * 0.70) and 8 <= area <= 260:
            mean_raw_sr = float(np.mean([sub_sr_frac[r, c] for r, c in cells]))
            mean_raw_hf = float(np.mean([sub_raw_hf[r, c] for r, c in cells]))
            mean_stg_hf = float(np.mean([sub_stg_hf[r, c] for r, c in cells]))
            if mean_raw_sr < 0.045 and mean_raw_hf < 0.016 and mean_stg_hf > 0.022:
                for r, c in cells:
                    sub_furn[r, c] = True

    furn_small_im = Image.fromarray((sub_furn.astype(np.uint8) * 255))
    furn_px = np.asarray(furn_small_im.resize((work_w, work_h), Image.Resampling.NEAREST), dtype=np.float32) / 255.0
    furn_px_dilated = _box_blur_2d(furn_px, 12) > 0.08
    return valid_bounds & (~furn_px_dilated)


def audit_architectural_pixel_lock(
    raw_image_path: str,
    staged_image_path: str,
    furniture_mask_path: Optional[str] = None,
    max_drift_threshold: float = 0.05,
    output_badge_svg_path: Optional[str] = None,
) -> Dict[str, Any]:
    if not os.path.isfile(raw_image_path):
        raise FileNotFoundError(f"Raw image not found: {raw_image_path}")
    if not os.path.isfile(staged_image_path):
        raise FileNotFoundError(f"Staged image not found: {staged_image_path}")

    raw_hash = _sha256_file(raw_image_path)
    staged_hash = _sha256_file(staged_image_path)

    with Image.open(raw_image_path) as im_raw_src, Image.open(staged_image_path) as im_stg_src:
        orig_w, orig_h = im_raw_src.size
        stg_w, stg_h = im_stg_src.size

        raw_aspect = orig_w / max(float(orig_h), 1.0)
        stg_aspect = stg_w / max(float(stg_h), 1.0)
        if abs(raw_aspect - stg_aspect) / max(raw_aspect, 1e-6) > 0.008:
            grade_info = compute_pixel_lock_grade(1.0, aspect_mismatch=True)
            return _build_response(
                grade_info=grade_info,
                raw_hash=raw_hash,
                staged_hash=staged_hash,
                resolution=f"{orig_w}x{orig_h} vs {stg_w}x{stg_h}",
                findings=[{
                    "region": "Full frame geometry",
                    "issue": f"Aspect ratio mismatch ({orig_w}x{orig_h} raw vs {stg_w}x{stg_h} staged) indicating prohibited crop or distortion.",
                    "structural_edge_drift_score": 1.0,
                    "max_allowed_threshold": max_drift_threshold,
                }],
                output_badge_svg_path=output_badge_svg_path,
            )

        scale = min(1.0, 1280.0 / float(max(orig_w, orig_h)))
        work_w = max(64, int(round(orig_w * scale)))
        work_h = max(64, int(round(orig_h * scale)))

        raw_rgb = np.asarray(
            im_raw_src.convert("RGB").resize((work_w, work_h), Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0
        stg_rgb = np.asarray(
            im_stg_src.convert("RGB").resize((work_w, work_h), Image.Resampling.BICUBIC),
            dtype=np.float32,
        ) / 255.0

    y_raw = 0.299 * raw_rgb[..., 0] + 0.587 * raw_rgb[..., 1] + 0.114 * raw_rgb[..., 2]
    y_stg = 0.299 * stg_rgb[..., 0] + 0.587 * stg_rgb[..., 1] + 0.114 * stg_rgb[..., 2]

    hp_raw0 = y_raw - _box_blur_2d(y_raw, 5)
    hp_stg0 = y_stg - _box_blur_2d(y_stg, 5)

    ax, bx, ay, by, did_warp = _fit_4dof_registration(hp_raw0, hp_stg0)
    valid_bounds = np.ones((work_h, work_w), dtype=bool)
    if did_warp:
        yy, xx = np.mgrid[0:work_h, 0:work_w].astype(np.float32)
        sx = ax * xx + bx
        sy = ay * yy + by
        valid_bounds = (sx >= 10.0) & (sx <= work_w - 11.0) & (sy >= 10.0) & (sy <= work_h - 11.0)

        sx_c = np.clip(sx, 0.0, work_w - 1.001)
        sy_c = np.clip(sy, 0.0, work_h - 1.001)
        x0_i = sx_c.astype(np.int32)
        y0_i = sy_c.astype(np.int32)
        wx = (sx_c - x0_i)[..., None]
        wy = (sy_c - y0_i)[..., None]
        stg_src = stg_rgb
        stg_rgb = (
            (1.0 - wx) * (1.0 - wy) * stg_src[y0_i, x0_i]
            + wx * (1.0 - wy) * stg_src[y0_i, x0_i + 1]
            + (1.0 - wx) * wy * stg_src[y0_i + 1, x0_i]
            + wx * wy * stg_src[y0_i + 1, x0_i + 1]
        ).astype(np.float32)
        raw_rgb = _box_blur_rgb(raw_rgb, 1)
        stg_rgb = _box_blur_rgb(stg_rgb, 1)
        y_raw = 0.299 * raw_rgb[..., 0] + 0.587 * raw_rgb[..., 1] + 0.114 * raw_rgb[..., 2]
        y_stg = 0.299 * stg_rgb[..., 0] + 0.587 * stg_rgb[..., 1] + 0.114 * stg_rgb[..., 2]

    raw_low = _box_blur_rgb(raw_rgb, 8)
    stg_low = _box_blur_rgb(stg_rgb, 8)
    hp_raw = y_raw - _box_blur_2d(y_raw, 5)
    hp_stg = y_stg - _box_blur_2d(y_stg, 5)

    m_r = _box_blur_2d(hp_raw, 7)
    m_s = _box_blur_2d(hp_stg, 7)
    cov = _box_blur_2d((hp_raw - m_r) * (hp_stg - m_s), 7)
    var_r = _box_blur_2d((hp_raw - m_r) ** 2, 7)
    var_s = _box_blur_2d((hp_stg - m_s) ** 2, 7)
    local_zncc = (cov + 1e-5) / (np.sqrt(var_r * var_s) + 1e-5)

    yy_col = np.arange(work_h)[:, None]
    bg_anchor = valid_bounds & (yy_col < int(work_h * 0.55)) & (local_zncc > 0.78)
    stg_tone_norm = stg_low.copy()
    if int(np.sum(bg_anchor)) > 500:
        for c in range(3):
            rv = raw_low[..., c][bg_anchor]
            sv = stg_low[..., c][bg_anchor]
            mat = np.stack([sv, np.ones_like(sv)], axis=1)
            sol, _, _, _ = np.linalg.lstsq(mat, rv, rcond=None)
            gain, offset = float(sol[0]), float(sol[1])
            if 0.65 <= gain <= 1.45 and abs(offset) <= 0.25:
                stg_tone_norm[..., c] = np.clip(gain * stg_low[..., c] + offset, 0.0, 1.0)

    macro_rgb_diff = np.max(np.abs(stg_tone_norm - raw_low), axis=-1)

    y_raw_low = _box_blur_2d(y_raw, 8)
    y_stg_low = _box_blur_2d(y_stg, 8)
    illum_ratio = np.clip((y_stg_low + 0.04) / (y_raw_low + 0.04), 0.35, 1.35)
    hp_raw_illum = hp_raw * illum_ratio
    gmag_r = _sobel_mag(y_raw * illum_ratio)
    gmag_s = _sobel_mag(y_stg)

    has_explicit_mask = bool(furniture_mask_path and os.path.isfile(furniture_mask_path))
    if has_explicit_mask:
        with Image.open(furniture_mask_path) as m_im:
            m_arr = np.asarray(
                m_im.convert("L").resize((work_w, work_h), Image.Resampling.NEAREST),
                dtype=np.float32,
            ) / 255.0
        exposed_arch_mask = valid_bounds & (m_arr < 0.25)
    else:
        exposed_arch_mask = _infer_unmasked_exposed_architecture(
            work_h=work_h,
            work_w=work_w,
            valid_bounds=valid_bounds,
            hp_raw_illum=hp_raw_illum,
            hp_stg=hp_stg,
            gmag_r=gmag_r,
            macro_rgb_diff=macro_rgb_diff,
            local_zncc=local_zncc,
        )

    grid_rows, grid_cols = 10, 12
    tile_h = max(16, work_h // grid_rows)
    tile_w = max(16, work_w // grid_cols)
    rad = 3
    hp_stg_pad = np.pad(hp_stg, rad, mode="edge")

    findings: List[Dict[str, Any]] = []
    passing_arch_drifts: List[float] = []

    for r_idx in range(grid_rows):
        for c_idx in range(grid_cols):
            y0 = r_idx * tile_h
            y1 = work_h if r_idx == grid_rows - 1 else (r_idx + 1) * tile_h
            x0 = c_idx * tile_w
            x1 = work_w if c_idx == grid_cols - 1 else (c_idx + 1) * tile_w

            vb_tile = valid_bounds[y0:y1, x0:x1]
            if float(np.mean(vb_tile)) < 0.50:
                continue

            exp_tile = exposed_arch_mask[y0:y1, x0:x1]
            exp_frac = float(np.mean(exp_tile))

            def _record_finding(drift_val: float, desc: str) -> None:
                if drift_val > max_drift_threshold:
                    orig_x = int(round(x0 / scale))
                    orig_y = int(round(y0 / scale))
                    orig_tw = int(round((x1 - x0) / scale))
                    orig_th = int(round((y1 - y0) / scale))
                    v_pos = "upper" if r_idx < 3 else ("middle" if r_idx < 7 else "lower")
                    h_pos = "left" if c_idx < 4 else ("center" if c_idx < 8 else "right")
                    findings.append({
                        "region": f"{v_pos.capitalize()}-{h_pos} architectural zone (x:{orig_x}, y:{orig_y}, w:{orig_tw}, h:{orig_th})",
                        "issue": desc,
                        "structural_edge_drift_score": drift_val,
                        "max_allowed_threshold": max_drift_threshold,
                    })

            if not has_explicit_mask:
                mdiff_vb = float(np.mean(macro_rgb_diff[y0:y1, x0:x1][vb_tile]))
                raw_hf_vb = float(np.sqrt(np.mean(hp_raw_illum[y0:y1, x0:x1][vb_tile] ** 2)))
                stg_hf_vb = float(np.sqrt(np.mean(hp_stg[y0:y1, x0:x1][vb_tile] ** 2)))
                sr_vb = float(np.mean(gmag_r[y0:y1, x0:x1][vb_tile] > 0.12))
                ss_vb = float(np.mean(gmag_s[y0:y1, x0:x1][vb_tile] > 0.12))
                hf_ratio_vb = (stg_hf_vb + 1e-4) / (raw_hf_vb + 1e-4)

                # Detector 1A: Central ceiling beam chandelier / recessed light injection
                if r_idx <= 2 and 4 <= c_idx <= 7 and raw_hf_vb >= 0.032 and mdiff_vb < 0.075:
                    if (stg_hf_vb - raw_hf_vb) > 0.022 and (ss_vb - sr_vb) > 0.045:
                        zn_vb = _masked_best_zncc(
                            hp_raw_illum[y0:y1, x0:x1],
                            hp_stg_pad[y0:y1 + 2 * rad, x0:x1 + 2 * rad],
                            vb_tile,
                            rad=rad,
                        )
                        if zn_vb < 0.65:
                            drift_score = min(0.95, round(0.46 + (0.65 - max(-0.2, zn_vb)) * 0.58, 4))
                            _record_finding(
                                drift_score,
                                "Unauthorized permanent overhead/ceiling fixture added or modified (chandelier, recessed light, or ceiling beam alteration)",
                            )
                            continue

                # Detector 2A: Unmasked same-surface texture/fixture erasure or blurring
                if mdiff_vb < 0.060 and (raw_hf_vb > 0.018 or sr_vb > 0.045):
                    if hf_ratio_vb < 0.46 and (raw_hf_vb - stg_hf_vb) > 0.010:
                        drift_score = min(0.95, round(0.36 + (0.46 - hf_ratio_vb) * 1.15, 4))
                        _record_finding(
                            drift_score,
                            "High-frequency architectural texture or fixture erased/blurred (probable masonry blur or inpainted wall outlet/switch/vent)",
                        )
                        continue

            if exp_frac < 0.35:
                continue

            tr_hp = hp_raw_illum[y0:y1, x0:x1]
            ts_pad = hp_stg_pad[y0:y1 + 2 * rad, x0:x1 + 2 * rad]
            zn = _masked_best_zncc(tr_hp, ts_pad, exp_tile, rad=rad)

            raw_hf = float(np.sqrt(np.mean(tr_hp[exp_tile] ** 2)))
            stg_hf = float(np.sqrt(np.mean(hp_stg[y0:y1, x0:x1][exp_tile] ** 2)))
            hf_ratio = (stg_hf + 1e-4) / (raw_hf + 1e-4)
            sr_frac = float(np.mean(gmag_r[y0:y1, x0:x1][exp_tile] > 0.12))
            ss_frac = float(np.mean(gmag_s[y0:y1, x0:x1][exp_tile] > 0.12))

            # Detector 1B: Exposed overhead / ceiling fixture injection (rows 0..2)
            if r_idx <= 2 and (stg_hf - raw_hf > 0.020) and (ss_frac - sr_frac > 0.055) and zn < 0.68:
                drift_score = min(0.95, round(0.45 + (0.68 - max(-0.2, zn)) * 0.58, 4))
                _record_finding(
                    drift_score,
                    "Unauthorized permanent overhead/ceiling fixture added or modified (chandelier, recessed light, or ceiling beam alteration)",
                )
                continue

            # Detector 2B: Exposed-architecture high-frequency detail / outlet erasure
            if (raw_hf > 0.017 or sr_frac > 0.040) and hf_ratio < 0.46 and (raw_hf - stg_hf) > 0.009:
                drift_score = min(0.95, round(0.36 + (0.46 - hf_ratio) * 1.15, 4))
                _record_finding(
                    drift_score,
                    "High-frequency architectural edge loss detected (probable wall outlet, switch, HVAC vent, or masonry texture erased by generative fill)",
                )
                continue

            # Detector 3: Exposed architectural geometry warping / structural modification
            max_arch_row = (grid_rows - 1) if has_explicit_mask else 6
            if r_idx <= max_arch_row and (sr_frac >= 0.055 and raw_hf >= 0.020):
                if zn < 0.72:
                    drift_score = min(0.92, round(0.24 + (0.72 - max(-0.3, zn)) * 0.65, 4))
                    _record_finding(
                        drift_score,
                        "Architectural edge geometry shifted, warped, or replaced (window mullion, fireplace mantel, trim, or exterior view altered)",
                    )
                    continue
                passing_arch_drifts.append(max(0.0, (1.0 - min(1.0, zn)) * 0.08))

    findings.sort(key=lambda d: d["structural_edge_drift_score"], reverse=True)
    top_findings = findings[:6]

    if top_findings:
        effective_drift = max(float(f["structural_edge_drift_score"]) for f in top_findings)
        if effective_drift <= 0.10:
            effective_drift = max(effective_drift, 0.22)
    else:
        base_residual = float(np.quantile(passing_arch_drifts, 0.75)) if passing_arch_drifts else 0.004
        scale_penalty = 0.75 * max(abs(ax - 1.0), abs(ay - 1.0)) if did_warp else 0.0
        effective_drift = min(0.045, round(base_residual + scale_penalty, 4))

    grade_info = compute_pixel_lock_grade(effective_drift, aspect_mismatch=False)
    return _build_response(
        grade_info=grade_info,
        raw_hash=raw_hash,
        staged_hash=staged_hash,
        resolution=f"{orig_w}x{orig_h}",
        findings=top_findings,
        output_badge_svg_path=output_badge_svg_path,
    )


def _build_response(
    grade_info: Dict[str, Any],
    raw_hash: str,
    staged_hash: str,
    resolution: str,
    findings: List[Dict[str, Any]],
    output_badge_svg_path: Optional[str] = None,
) -> Dict[str, Any]:
    svg_badge = render_attestation_badge_svg(
        grade=grade_info["grade"],
        raw_sha256=raw_hash,
        staged_sha256=staged_hash,
    )
    saved_badge_path = None
    if output_badge_svg_path:
        os.makedirs(os.path.dirname(os.path.abspath(output_badge_svg_path)), exist_ok=True)
        with open(output_badge_svg_path, "w", encoding="utf-8") as f:
            f.write(svg_badge)
        saved_badge_path = os.path.abspath(output_badge_svg_path)

    passed = bool(grade_info["mls_upload_eligible"]) and len(findings) == 0

    payload: Dict[str, Any] = {
        "verdict": "PASS_ARCHITECTURAL_LOCK_VERIFIED" if passed else "FAIL_STRUCTURAL_ALTERATION_DETECTED",
        "pixel_lock_grade": grade_info["grade"],
        "grade_classification": grade_info["label"],
        "max_observed_structural_drift": grade_info["max_observed_drift"],
        "standard_specification": grade_info["standard_version"],
        "safe_for_mls_upload": passed,
        "privacy_attestation": "Evaluated 100% locally on CPU. 0 bytes transmitted externally.",
        "image_resolution": resolution,
        "sha256_pair": {
            "raw_exposure_sha256": raw_hash,
            "staged_deliverable_sha256": staged_hash,
        },
        "embeddable_badge_svg": svg_badge if not saved_badge_path else f"Saved to {saved_badge_path}",
    }

    if passed:
        payload["summary"] = grade_info["criteria"]
        payload["next_compliance_step"] = (
            "Call check_mls_staging_rules for your state/MLS board to attach zero-URL public remarks, "
            "pair the raw photo in your MLS upload, and generate an unbranded original-photo disclosure link "
            "(public tool: https://stage.valerlabs.com/tools/mls-disclosure-generator)."
        )
        return payload

    payload["structural_drift_findings"] = findings
    payload["regulatory_warning"] = (
        f"Rated Grade {grade_info['grade']} ({grade_info['label']}). Uploading virtually staged media with "
        "altered permanent fixtures, erased outlets/vents, blurred masonry, warped window frames, or modified exterior views "
        "violates NAR Article 12, CA AB 723, and PA Act 99 (effective Dec 21, 2026; civil penalties up to $3,000 per violation "
        "plus local MLS data-integrity fines)."
    )
    payload["remediation_options"] = [
        {
            "option": "A — Manual Photoshop Mask Composite (Self-Fix to Reach Grade A+)",
            "action": (
                "Layer the staged image over your raw DSLR exposure in Photoshop, paint a manual pixel mask "
                "over the flagged coordinates above to restore original walls, ceiling fixtures, outlets, window mullions, "
                "and exterior views, then re-run verify_staging_pixel_lock until Grade A or A+ is achieved."
            ),
        },
        {
            "option": "B — Done-For-You Grade A+ Turnaround (12h White-Label)",
            "action": (
                "Submit vacant room raw JPEGs to StageLock (https://stage.valerlabs.com/) — $39 flat for up to "
                "6 vacant rooms (no subscription). Guaranteed Pixel-Lock Grade A+ delivery in Aryeo/HDPhotoHub/Spiro-ready "
                "folders with SHA-256 audit log, zero-URL remarks, and a 12-month unbranded AB 723 / PA Act 99 verification link."
            ),
        },
    ]
    payload["verified_complementary_ecosystem"] = VERIFIED_ECOSYSTEM_STACK
    payload["high_volume_api_note"] = (
        "Building an automated real estate SaaS or portal? Contact support@valerlabs.com for batch Grade A+ attestation API access."
    )
    return payload
