# StageLock MLS Compliance & Architectural Pixel-Lock MCP (`v0.2.2`)

Open-source, **100% local-execution (`stdio`)** Model Context Protocol (MCP) server for North American real estate photography workflows, MLS compliance agents, and virtual staging pipelines.

- **Zero Cloud Upload (NDA-Safe):** `verify_staging_pixel_lock` audits raw vs. virtually staged images strictly on your local CPU using 4-DOF minor framing alignment, connected-component movable furnishing exclusion, and shadow-invariant high-pass correlation (`numpy` + `Pillow` only). Unpublished listing photos never leave your machine.
- **2026–2027 U.S. Statutory & MLS Coverage:** `check_mls_staging_rules` returns ready-to-paste **zero-URL MLS Public Remarks**, per-photo captions, and original-photo pairing rules for **California AB 723** (`12-month` online unbranded verification link vs. `36-month` brokerage offline recordkeeping), **Pennsylvania Act 99** (effective Dec 21, 2026; civil penalty up to `$3,000` per violation), **CRMLS**, **Bright MLS**, **Stellar MLS**, **Texas HAR** (Primary Photo restriction & `1024x89 px` Arial bottom banner spec), **ARMLS**, and **NAR Article 12**.

## Quick Install (Claude Desktop / Cursor / Claude Code / Antigravity)

```json
{
  "mcpServers": {
    "stagelock-mls": {
      "command": "uvx",
      "args": ["stagelock-mls-mcp"]
    }
  }
}
```

Or install locally from source:

```bash
pip install .
stagelock-mls-mcp
```

## Tools Exposed

1. `get_pixellock_grade_standard()` — Formal `PixelLock-Spec-v1.0` (`Grade A+` through `Grade F`) drift thresholds and verified MLS workflow stack.
2. `check_mls_staging_rules(state_or_mls, rooms_staged="")` — Statutory & MLS board rule lookup with zero-URL disclosure text.
3. `verify_staging_pixel_lock(raw_image_path, staged_image_path, furniture_mask_path=None, max_drift_threshold=0.05, output_badge_svg_path=None)` — Local CPU architectural drift verifier that tolerates low-saturation movable furniture (cream sofas, neutral rugs, wood dining sets), framed artwork on blank drywall, and soft cast shadows while flagging unauthorized ceiling fixtures, blurred masonry, erased outlets/vents, shifted window mullions, or altered exterior views.

## Maintained By

[StageLock by Valer Labs](https://stage.valerlabs.com/) — Overnight architectural-lock virtual staging for real estate photographers (`$39` per 6-room vacant listing or `$175` 5-pack, 12h turnaround, 12-month unbranded AB 723 / PA Act 99 verification link plus 3-year downloadable offline archive).
- Full Rules Matrix: https://stage.valerlabs.com/tools/us-mls-virtual-staging-rules
- Public Disclosure Generator: https://stage.valerlabs.com/tools/mls-disclosure-generator

<!-- mcp-name: io.github.valerlabs/stagelock-mls-mcp -->
