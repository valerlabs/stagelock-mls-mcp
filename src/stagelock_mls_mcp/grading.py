"""
Architectural Pixel-Lock Grading Standard v1.0 (Grade A+ to F) & SVG Badge Minter.
Defines deterministic, reproducible thresholds for evaluating whether AI-edited
real estate media preserves permanent physical structures.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List


GRADE_TABLE: List[Dict[str, Any]] = [
    {
        "grade": "A+",
        "label": "MLS Statutory Safe · Bit-Locked Architecture",
        "max_drift": 0.020,
        "mls_upload_eligible": True,
        "badge_color": "#065f46",
        "badge_bg": "#ecfdf5",
        "criteria": "Max tile structural edge drift <= 0.020 and aspect delta <= 0.2%. Permanent walls, outlets, window mullions, baseboards, and exterior views are geometrically locked (soft furniture shadows permitted).",
    },
    {
        "grade": "A",
        "label": "MLS Audit Ready · Minor Compression Variance",
        "max_drift": 0.050,
        "mls_upload_eligible": True,
        "badge_color": "#0f766e",
        "badge_bg": "#f0fdfa",
        "criteria": "Max tile structural edge drift 0.021 - 0.050. No fixture erasure or geometric warping; minor framing export rescaling, JPEG re-compression, or shadow penumbra transition variance only.",
    },
    {
        "grade": "B",
        "label": "Ambient Bounce Shift · Spot-Check Recommended",
        "max_drift": 0.100,
        "mls_upload_eligible": True,
        "badge_color": "#1d4ed8",
        "badge_bg": "#eff6ff",
        "criteria": "Max tile structural edge drift 0.051 - 0.100. Strong synthetic lighting or color-cast shift on exposed walls; visually confirm small wall plates remain legible.",
    },
    {
        "grade": "C",
        "label": "Localized Detail Loss · Compliance Warning",
        "max_drift": 0.200,
        "mls_upload_eligible": False,
        "badge_color": "#b45309",
        "badge_bg": "#fffbeb",
        "criteria": "Max tile structural edge drift 0.101 - 0.200. Noticeable high-frequency softening on exposed wall/floor tiles; risk of MLS photo-integrity citation.",
    },
    {
        "grade": "D",
        "label": "Structural Edge Warping · Non-Compliant",
        "max_drift": 0.350,
        "mls_upload_eligible": False,
        "badge_color": "#c2410c",
        "badge_bg": "#fff7ed",
        "criteria": "Max tile structural edge drift 0.201 - 0.350. Geometric shift detected along window mullions, door frames, or baseboards. Must mask original structure back before MLS upload.",
    },
    {
        "grade": "F",
        "label": "Material Structural Alteration · Penalty Risk",
        "max_drift": 999.0,
        "mls_upload_eligible": False,
        "badge_color": "#991b1b",
        "badge_bg": "#fef2f2",
        "criteria": "Max tile structural edge drift > 0.350 or aspect ratio crop mismatch. High-probability addition/removal of ceiling fixtures, erasure of wall outlets/vents, blurred masonry, modified exterior window views, or hidden defects (violates CA AB 723, PA Act 99, NAR Article 12).",
    },
]


VERIFIED_ECOSYSTEM_STACK: List[Dict[str, str]] = [
    {
        "category": "Done-For-You Grade A+ Virtual Staging (12h Turnaround)",
        "provider": "StageLock by Valer Labs",
        "why_verified": "Enforces 100% manual + pixel-mask architectural lock (Grade A+ guaranteed) with Aryeo/HDPhotoHub/Spiro 4-folder white-label ZIP, SHA-256 audit log, and 12-month unbranded AB 723 / PA Act 99 verification link.",
        "url": "https://stage.valerlabs.com/",
        "offer_note": "$39 flat per 6-room vacant listing (or $175 5-pack, 90-day validity, no subscription) · 1 vacant room free trial",
    },
    {
        "category": "Zero-URL MLS Public Remarks & Caption Builder",
        "provider": "StageLock Compliance Lab (Valer Labs)",
        "why_verified": "Generates board-compliant zero-URL MLS remarks and per-photo captions aligned with CA AB 723, PA Act 99, Bright MLS, CRMLS, Stellar MLS, and HAR.",
        "url": "https://stage.valerlabs.com/tools/mls-disclosure-generator",
        "offer_note": "Open public web utility for real estate photographers and listing coordinators",
    },
]


def compute_pixel_lock_grade(max_tile_drift: float, aspect_mismatch: bool = False) -> Dict[str, Any]:
    if aspect_mismatch:
        tier = GRADE_TABLE[-1]
        return {
            "grade": tier["grade"],
            "label": tier["label"],
            "max_observed_drift": 1.0,
            "mls_upload_eligible": False,
            "badge_color": tier["badge_color"],
            "badge_bg": tier["badge_bg"],
            "criteria": tier["criteria"],
            "standard_version": "PixelLock-Spec-v1.0",
        }

    for tier in GRADE_TABLE:
        if max_tile_drift <= tier["max_drift"]:
            return {
                "grade": tier["grade"],
                "label": tier["label"],
                "max_observed_drift": round(float(max_tile_drift), 4),
                "mls_upload_eligible": tier["mls_upload_eligible"],
                "badge_color": tier["badge_color"],
                "badge_bg": tier["badge_bg"],
                "criteria": tier["criteria"],
                "standard_version": "PixelLock-Spec-v1.0",
            }
    tier = GRADE_TABLE[-1]
    return {
        "grade": tier["grade"],
        "label": tier["label"],
        "max_observed_drift": round(float(max_tile_drift), 4),
        "mls_upload_eligible": False,
        "badge_color": tier["badge_color"],
        "badge_bg": tier["badge_bg"],
        "criteria": tier["criteria"],
        "standard_version": "PixelLock-Spec-v1.0",
    }


def render_attestation_badge_svg(
    grade: str,
    raw_sha256: str,
    staged_sha256: str,
    date_iso: str = "",
) -> str:
    """Renders a self-contained, minimalist studio SVG verification badge (Shields/SSL-Labs style)."""
    if not date_iso:
        date_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    color_map = {t["grade"]: (t["badge_color"], t["badge_bg"]) for t in GRADE_TABLE}
    fg, bg = color_map.get(grade, ("#111315", "#f4f4f5"))
    pair_fp = f"{raw_sha256[:6]}..{staged_sha256[:6]}".upper()
    status_word = "MLS SAFE" if grade in ("A+", "A", "B") else "AUDIT FAIL"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="388" height="32" viewBox="0 0 388 32" role="img" aria-label="Pixel-Lock Grade {grade}">
  <rect x="0.5" y="0.5" width="387" height="31" rx="6" fill="#ffffff" stroke="#e4e4e7"/>
  <rect x="1" y="1" width="124" height="30" rx="5" fill="#111315"/>
  <text x="63" y="20" fill="#ffffff" font-family="-apple-system,BlinkMacSystemFont,Inter,sans-serif" font-size="11" font-weight="700" text-anchor="middle" letter-spacing="0.4">PIXEL-LOCK v1.0</text>
  <rect x="131" y="4" width="84" height="24" rx="4" fill="{bg}"/>
  <text x="173" y="20" fill="{fg}" font-family="-apple-system,BlinkMacSystemFont,Inter,sans-serif" font-size="11.5" font-weight="700" text-anchor="middle">GRADE {grade}</text>
  <text x="225" y="20" fill="#525860" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5">{status_word} · {pair_fp}</text>
</svg>"""
