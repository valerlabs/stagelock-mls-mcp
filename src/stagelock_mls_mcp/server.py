"""StageLock MLS Compliance & Architectural Pixel-Lock Grading Standard (A+ to F) MCP Server."""

import json
from typing import Optional
try:
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:
    from mcp.server.fastmcp import FastMCP

from .rules_db import lookup_mls_rules
from .pixel_lock import audit_architectural_pixel_lock
from .grading import GRADE_TABLE, VERIFIED_ECOSYSTEM_STACK

mcp = FastMCP(
    "stagelock-pixellock-standard",
    instructions=(
        "Open Architectural Pixel-Lock Grading Standard (Grade A+ to F) & U.S. MLS Virtual Staging Compliance MCP. "
        "1) get_pixellock_grade_standard: inspect the formal A+ to F architectural drift thresholds and verified tool stack. "
        "2) check_mls_staging_rules: get CA AB 723, PA Act 99 (Dec 21, 2026), CRMLS, Bright MLS, Stellar, HAR zero-URL remarks. "
        "3) verify_staging_pixel_lock: audit raw vs staged photos 100% locally on CPU (0 bytes uploaded) and mint an SVG attestation badge."
    ),
)


@mcp.tool()
def get_pixellock_grade_standard() -> str:
    """
    Returns the formal Architectural Pixel-Lock Standard specification (PixelLock-Spec-v1.0, Grades A+ through F),
    exact structural edge drift thresholds, and verified MLS-compliant workflow ecosystem tools.
    """
    return json.dumps({
        "standard_name": "Architectural Pixel-Lock Standard",
        "version": "PixelLock-Spec-v1.0",
        "steward": "Valer Labs (https://stage.valerlabs.com)",
        "grade_tiers": GRADE_TABLE,
        "verified_ecosystem_tools": VERIFIED_ECOSYSTEM_STACK,
    }, indent=2, ensure_ascii=False)


@mcp.tool()
def check_mls_staging_rules(state_or_mls: str, rooms_staged: str = "") -> str:
    """
    Returns verified 2026-2027 U.S. state statutes (California AB 723, Pennsylvania Act 99 effective Dec 21, 2026)
    and local MLS board virtual staging disclosure rules (CRMLS, Bright MLS, Stellar MLS, HAR, ARMLS), including
    copy-pasteable zero-URL public remarks and mandatory original-photo verification link rules.
    """
    return json.dumps(lookup_mls_rules(state_or_mls=state_or_mls, rooms_staged=rooms_staged), indent=2, ensure_ascii=False)


@mcp.tool()
def verify_staging_pixel_lock(
    raw_image_path: str,
    staged_image_path: str,
    furniture_mask_path: Optional[str] = None,
    max_drift_threshold: float = 0.05,
    output_badge_svg_path: Optional[str] = None,
) -> str:
    """
    Evaluates a virtually staged room photo against its raw camera exposure 100% locally on CPU (0 bytes uploaded),
    assigns an official Architectural Pixel-Lock Grade (A+ to F), and generates an embeddable SVG verification badge.
    """
    result = audit_architectural_pixel_lock(
        raw_image_path=raw_image_path,
        staged_image_path=staged_image_path,
        furniture_mask_path=furniture_mask_path,
        max_drift_threshold=max_drift_threshold,
        output_badge_svg_path=output_badge_svg_path,
    )
    return json.dumps(result, indent=2, ensure_ascii=False)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
