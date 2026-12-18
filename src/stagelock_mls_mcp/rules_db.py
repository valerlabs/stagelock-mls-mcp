"""Verified 2026-2027 U.S. State Statutes & MLS Board Virtual Staging Compliance Matrix."""

from typing import Dict, Any

RULES_MATRIX: Dict[str, Dict[str, Any]] = {
    "CA": {
        "jurisdiction": "California (AB 723 / CRMLS / Bay East / MetroList)",
        "statute_or_policy": "California Assembly Bill 723 (B&P Code § 10140.8), B&P Code § 10148 Recordkeeping & CRMLS Citation Policy",
        "compliance_risk_level": "STRICT_STATUTORY",
        "effective_status": "Active & Enforced (2026-2027)",
        "max_penalty_note": "DRE disciplinary action plus MLS fine tiers up to $2,500+ per citation for undisclosed alteration, structural distortion, or branded URL violations.",
        "original_photo_requirement": (
            "Mandatory: Whenever a digitally altered or virtually staged image is published, the unaltered original "
            "photograph MUST be provided alongside it or via a compliant unbranded comparison link during active marketing "
            "(standard online unbranded verification link hosting: 12 months; separate statutory brokerage offline "
            "recordkeeping duty under CA B&P Code § 10148: retain original/staged transaction & marketing records offline for 36 months / 3 years)."
        ),
        "prohibited_edits": [
            "Altering permanent walls, windows, baseboards, electrical outlets, switches, or HVAC vents",
            "Modifying or removing exterior window views, power lines, neighboring roofs, or street hazards",
            "Concealing material physical defects (cracks, water stains, damaged flooring)",
            "Pasting ANY URLs, studio names, or contact info inside MLS Public Remarks"
        ],
        "copy_paste_zero_url_public_remarks": (
            "Select photos have been digitally altered using AI-assisted virtual staging (movable furniture and decor "
            "added to vacant rooms) for illustrative purposes only. All permanent walls, flooring, windows, fixtures, "
            "and exterior views remain untouched. Unaltered original photos are included in the listing media set and "
            "via the dedicated unbranded media link."
        ),
        "per_photo_caption": "Digitally Altered / AI Virtually Staged (movable furniture and decor added). Unaltered original photo provided alongside this image.",
        "unbranded_media_field_rule": (
            "Place the 12-month online unbranded before-and-after verification URL ONLY in the MLS Unbranded Virtual Tour / "
            "Media URL slot (never in Public Remarks), and archive the downloadable offline verification bundle for the "
            "brokerage's 36-month (3-year) statutory offline retention file."
        )
    },
    "PA": {
        "jurisdiction": "Pennsylvania (PA Act 99 / Bright MLS / West Penn Multi-List)",
        "statute_or_policy": "Pennsylvania Act 99 (AI & Deceptive Advertising Amendment, effective Dec 21, 2026) & Bright MLS Rules",
        "compliance_risk_level": "STRICT_STATUTORY",
        "effective_status": "Statutory Enforcement Effective December 21, 2026",
        "max_penalty_note": (
            "State Real Estate Commission / statutory civil penalty up to $3,000 per violation (plus court costs), "
            "in addition to Bright MLS or local MLS board photo-integrity citations."
        ),
        "original_photo_requirement": (
            "Mandatory explicit AI/synthetic-media disclosure on or immediately adjacent to digitally altered media "
            "plus paired original raw views or unbranded verification access so consumers clearly see true physical condition."
        ),
        "prohibited_edits": [
            "Digitally renovating unfinished basements, changing wall paint/flooring materials, or hiding structural wear",
            "Adding or replacing permanent ceiling chandeliers/lighting fixtures, fireplace mantels, or built-in cabinetry",
            "Erasing radiator units, wall outlets, ceiling soffits, or exterior views",
            "Inserting branded watermarks, agent logos, or URLs into Bright MLS gallery frames or Public Remarks"
        ],
        "copy_paste_zero_url_public_remarks": (
            "Disclosure (PA Act 99): Select interior photos of vacant rooms have been digitally altered using AI "
            "virtual staging (movable furniture and decor added) to illustrate room layout potential. Permanent walls, "
            "floors, windows, lighting fixtures, outlets, and exterior views are unaltered. Untouched original "
            "photographs are included in this listing's photo gallery and unbranded media link."
        ),
        "per_photo_caption": "AI Virtually Staged (PA Act 99 Disclosure): Movable furniture digitally added via AI; permanent structure unaltered. See paired original photo.",
        "unbranded_media_field_rule": "Upload clean unwatermarked JPEGs to Bright MLS gallery, pair original vacant frames, and place unbranded 12-month verification link in Unbranded Media URL."
    },
    "FL": {
        "jurisdiction": "Florida (Stellar MLS / Miami REALTORS / BeachesMLS)",
        "statute_or_policy": "Stellar MLS Automatic Fine Policy & FREC Misleading Advertising Rules (F.S. § 475.25)",
        "compliance_risk_level": "HIGH_MLS_ENFORCEMENT",
        "effective_status": "Active Automated Compliance Audits (2026)",
        "max_penalty_note": "Immediate MLS compliance citations and fine schedules up to $2,500+ for undisclosed virtual staging, structural edits, or links in Public Remarks.",
        "original_photo_requirement": "Strongly recommended / required by board audit when buyer clarity is affected: pair raw vacant exposure directly next to staged frame and disclose in Public Remarks without URLs.",
        "prohibited_edits": [
            "Altering lanai/pool views, hurricane shutter tracks, wall outlets, or tile grout lines",
            "Adding permanent cabinetry, kitchen islands, or built-in lighting fixtures that do not exist",
            "Including any watermarks, text overlays on MLS primary photos, or URLs in Public Remarks"
        ],
        "copy_paste_zero_url_public_remarks": (
            "One or more vacant room photos have been virtually staged with digital furniture and decor for "
            "visualization purposes only. All permanent architectural features, flooring, windows, and exterior "
            "views remain untouched, with original vacant photos included in the listing gallery."
        ),
        "per_photo_caption": "Virtually Staged — digital furniture added to vacant room; permanent structure and views unaltered.",
        "unbranded_media_field_rule": "Keep MLS frames 100% free of text stamps/logos if board prohibits overlays; use per-photo caption + zero-URL Public Remarks + Unbranded Virtual Tour link."
    },
    "TX": {
        "jurisdiction": "Texas (HAR - Houston / NTREIS - Dallas / ACTRIS - Austin)",
        "statute_or_policy": "HAR MLS Virtual Staging Policy & TREC Advertising Honesty Rules (22 TAC § 535.154)",
        "compliance_risk_level": "HIGH_MLS_ENFORCEMENT",
        "effective_status": "Active (2026-2027)",
        "max_penalty_note": "TREC administrative penalties and HAR / local Texas MLS data-integrity fines and primary-photo removal for non-compliant virtual staging.",
        "original_photo_requirement": (
            "HAR Exception & Pairing Rule: Virtually staged images are strictly PROHIBITED as the MLS Primary Photo "
            "(lead listing photo must be an unaltered photograph). Include unaltered vacant room photos in the gallery "
            "and follow local board disclosure format: if using HAR on-image bottom banner disclosure, conform to HAR's "
            "1024x89 px Arial bottom disclosure bar specification, or separate clean MLS frames from disclosed marketing "
            "tracks per local board rules."
        ),
        "prohibited_edits": [
            "Setting a virtually staged image as the MLS Primary Photo (lead/cover photo) in HAR",
            "Covering foundation cracks, drywall patches, HVAC grilles, or electrical outlets",
            "Changing exterior fence lines, neighboring structures, or lawn condition without explicit separation",
            "Embedding clickable links or studio credits inside MLS Public Remarks"
        ],
        "copy_paste_zero_url_public_remarks": (
            "Select interior photos of vacant rooms feature virtual staging (movable digital furniture and decor only; "
            "primary listing photo is unaltered). No permanent walls, floors, fixtures, outlets, or exterior views "
            "were modified. Unaltered original room photos are provided in the photo gallery."
        ),
        "per_photo_caption": "Virtually Staged: Movable digital furniture added to vacant room (not used as Primary Photo). Original vacant photo included.",
        "unbranded_media_field_rule": (
            "Never set a virtually staged frame as Primary Photo in HAR; apply either HAR's compliant 1024x89 px Arial "
            "bottom disclosure bar where required or separated clean/disclosed delivery tracks, and place any unbranded "
            "comparison link exclusively in the Unbranded Virtual Tour URL."
        )
    },
    "AZ": {
        "jurisdiction": "Arizona (ARMLS Photo Integrity Policy)",
        "statute_or_policy": "ARMLS Virtual Staging & Photo Integrity Rules",
        "compliance_risk_level": "HIGH_MLS_ENFORCEMENT",
        "effective_status": "Active (2026)",
        "max_penalty_note": "Photo removal and escalating MLS monetary fines.",
        "original_photo_requirement": "Permitted strictly for movable furnishings/decor; pairing unaltered vacant exposure prevents misrepresentation disputes.",
        "prohibited_edits": [
            "Removing power lines, changing desert/mountain view corridors, or altering permanent flooring/walls",
            "Adding virtual landscaping or permanent structural upgrades",
            "Placing URLs or promotional text in Public Remarks"
        ],
        "copy_paste_zero_url_public_remarks": (
            "Select vacant interior photos have been virtually staged with movable furnishings only. "
            "Permanent walls, flooring, fixtures, and exterior views are unaltered; original vacant photos are included."
        ),
        "per_photo_caption": "Virtually Staged (movable furnishings only; permanent structure and views untouched).",
        "unbranded_media_field_rule": "Use Unbranded Virtual Tour / Media field only for external before/after verification links."
    },
    "US_DEFAULT": {
        "jurisdiction": "United States National Baseline (NAR Code of Ethics Article 12 'True Picture')",
        "statute_or_policy": "NAR Code of Ethics Article 12, Standard of Practice 12-10",
        "compliance_risk_level": "MANDATORY_ETHICS_BASELINE",
        "effective_status": "Active Nationwide (2026-2027)",
        "max_penalty_note": "REALTOR® ethics violations and state commission fines for failing to present a true picture in real estate representations.",
        "original_photo_requirement": "Pair unaltered raw exposures with virtually staged frames and provide clear disclosure without violating local MLS zero-URL remark policies.",
        "prohibited_edits": [
            "Altering permanent architectural elements (walls, windows, floors, outlets, vents, ceilings, permanent lighting)",
            "Modifying exterior views or concealing material property defects",
            "Inserting URLs or brokerage/vendor branding into MLS Public Remarks"
        ],
        "copy_paste_zero_url_public_remarks": (
            "Select photos of vacant rooms have been digitally altered (virtual furniture and decor added) "
            "for illustrative purposes only. All permanent architectural structures, fixtures, and exterior "
            "views remain untouched. Unaltered original photos are available in the listing media set."
        ),
        "per_photo_caption": "Virtually Staged — movable digital furniture added; permanent architecture unaltered.",
        "unbranded_media_field_rule": "Never paste URLs in MLS Public Remarks; use only your board's Unbranded Virtual Tour / Media URL slot."
    }
}

ALIASES = {
    "CALIFORNIA": "CA", "AB723": "CA", "AB 723": "CA", "CRMLS": "CA",
    "PENNSYLVANIA": "PA", "ACT99": "PA", "ACT 99": "PA", "BRIGHT": "PA", "BRIGHT MLS": "PA",
    "FLORIDA": "FL", "STELLAR": "FL", "STELLAR MLS": "FL", "SEFMLS": "FL", "MIAMI": "FL",
    "TEXAS": "TX", "HAR": "TX", "NTREIS": "TX", "ACTRIS": "TX",
    "ARIZONA": "AZ", "ARMLS": "AZ",
}


def lookup_mls_rules(state_or_mls: str, rooms_staged: str = "") -> Dict[str, Any]:
    key_raw = (state_or_mls or "").strip().upper()
    code = key_raw if key_raw in RULES_MATRIX else ALIASES.get(key_raw, "")
    if not code:
        for alias, target in ALIASES.items():
            if alias in key_raw:
                code = target
                break
    if not code:
        code = "US_DEFAULT"

    entry = dict(RULES_MATRIX[code])
    remarks = entry["copy_paste_zero_url_public_remarks"]
    if rooms_staged and rooms_staged.strip():
        clean_rooms = rooms_staged.strip()
        if "Select interior photos" in remarks:
            remarks = remarks.replace("Select interior photos", f"Select interior photos ({clean_rooms})", 1)
        elif "Select photos" in remarks:
            remarks = remarks.replace("Select photos", f"Select photos ({clean_rooms})", 1)
        elif "One or more vacant room photos" in remarks:
            remarks = remarks.replace("One or more vacant room photos", f"Vacant room photos ({clean_rooms})", 1)

    return {
        "matched_rule_code": code,
        "jurisdiction": entry["jurisdiction"],
        "statute_or_policy": entry["statute_or_policy"],
        "compliance_risk_level": entry["compliance_risk_level"],
        "effective_status": entry["effective_status"],
        "max_penalty_note": entry["max_penalty_note"],
        "original_photo_requirement": entry["original_photo_requirement"],
        "prohibited_edits": entry["prohibited_edits"],
        "copy_paste_zero_url_public_remarks": remarks,
        "per_photo_mls_caption": entry["per_photo_caption"],
        "unbranded_media_field_rule": entry["unbranded_media_field_rule"],
        "reference_authority": {
            "maintained_by": "StageLock Compliance Lab (Valer Labs)",
            "full_state_by_state_matrix_url": "https://stage.valerlabs.com/tools/us-mls-virtual-staging-rules",
            "interactive_disclosure_builder_url": "https://stage.valerlabs.com/tools/mls-disclosure-generator",
            "turnkey_pixel_locked_service_note": (
                "Need done-for-you virtual staging guaranteed to lock walls, outlets, and exterior views? "
                "StageLock (https://stage.valerlabs.com/) delivers up to 6 vacant rooms in 12 hours ($39 flat, no subscription) "
                "with clean Aryeo/HDPhotoHub/Spiro folders, SHA-256 audit log, zero-URL remarks, and a 12-month unbranded "
                "online verification link (plus downloadable 3-year offline brokerage archive)."
            )
        }
    }
