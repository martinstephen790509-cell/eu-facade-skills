#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Statutory readiness checker for EU EPBD 2024/1275, EU CPR 2024/3110, EU CBAM 2023/956, and EPD presence.

Built strictly from published EU statutory texts (amtliche Werke, section 5 Abs. 1 UrhG).
Documentation field checklist only; not a customs, tax, or conformity declaration.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

NOTICE = (
    "Informational EU statutory documentation checklist under MIT License (AS IS, no warranty). "
    "Not a binding customs, tax, or conformity declaration (Art. 61 BayBO; section 145 BGB)."
)

CBAM_FACADE_CN_CODES = {
    "7604": "Aluminium bars, rods and profiles (sub-frame rails / extrusions)",
    "7606": "Aluminium plates, sheets and strip > 0.2 mm (cladding / flashings)",
    "7610": "Aluminium structures and parts of structures (facade assemblies)",
    "7308": "Iron or steel structures and parts of structures (brackets / anchors)",
}


def evaluate_eu_readiness(
    building_type: str,
    useful_floor_area_m2: float,
    new_build: bool = True,
    cn_codes: list[str] | None = None,
    non_eu_import: bool = False,
    has_dopc: bool = False,
    has_dpp_fields: bool = False,
    has_epd: bool = False,
    epd_reference: str | None = None,
) -> dict[str, Any]:
    btype = building_type.strip().lower()
    if btype not in {"public", "non_residential", "residential"}:
        raise ValueError("building_type must be one of: public, non_residential, residential.")
    if useful_floor_area_m2 < 0:
        raise ValueError("useful_floor_area_m2 must be non-negative.")

    epbd_triggered = new_build and btype in {"public", "non_residential"} and useful_floor_area_m2 > 250.0

    matched_cbam: list[dict[str, str]] = []
    for raw_code in cn_codes or []:
        code = raw_code.strip().replace(" ", "")[:4]
        if code in CBAM_FACADE_CN_CODES:
            matched_cbam.append({"cn_prefix": code, "scope": CBAM_FACADE_CN_CODES[code]})

    cbam_reporting_flag = bool(matched_cbam) and non_eu_import

    gaps: list[str] = []
    if not has_dopc:
        gaps.append("Missing EU CPR 2024/3110 Declaration of Performance and Conformity (DoP&C) record.")
    if not has_dpp_fields:
        gaps.append("Missing EU CPR 2024/3110 Digital Product Passport (DPP) metadata readiness fields.")
    if not has_epd:
        gaps.append("Missing EN 15804+A2 Environmental Product Declaration (EPD) document reference.")
    if cbam_reporting_flag:
        gaps.append("Non-EU import with CBAM Annex I CN codes flagged: collect supplier embedded-emissions data.")

    return {
        "notice": NOTICE,
        "inputs": {
            "building_type": btype,
            "useful_floor_area_m2": useful_floor_area_m2,
            "new_build": new_build,
            "cn_codes": cn_codes or [],
            "non_eu_import": non_eu_import,
            "has_dopc": has_dopc,
            "has_dpp_fields": has_dpp_fields,
            "has_epd": has_epd,
            "epd_reference": epd_reference,
        },
        "epbd_2024_1275": {
            "article": "Directive (EU) 2024/1275 Art. 10",
            "milestone_date": "2026-12-31",
            "solar_deployment_triggered": epbd_triggered,
            "note": (
                "New public or non-residential building > 250 m2 useful floor area triggers Art. 10 solar milestone."
                if epbd_triggered
                else "Does not match the 31 Dec 2026 new public/non-residential > 250 m2 trigger; verify later EPBD dates."
            ),
        },
        "eu_cpr_2024_3110": {
            "articles": "Regulation (EU) 2024/3110 Arts. 15, 75-78, 92",
            "penalty_enforceability_date": "2027-01-08",
            "dopc_present": has_dopc,
            "dpp_fields_present": has_dpp_fields,
            "status": "READY" if (has_dopc and has_dpp_fields) else "ACTION_REQUIRED",
        },
        "eu_cbam_2023_956": {
            "basis": "Regulation (EU) 2023/956 Annex I",
            "matched_cn_codes": matched_cbam,
            "non_eu_import": non_eu_import,
            "cbam_reporting_flag": cbam_reporting_flag,
        },
        "epd_en15804_presence": {
            "standard_pointer": "EN 15804+A2 (presence check only)",
            "epd_present": has_epd,
            "epd_reference": epd_reference or "",
            "status": "PRESENT" if has_epd else "MISSING",
        },
        "gap_count": len(gaps),
        "gaps": gaps,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="EU EPBD / CPR / CBAM / EPD readiness checker.")
    parser.add_argument("--building-type", required=True, choices=["public", "non_residential", "residential"])
    parser.add_argument("--useful-floor-area-m2", type=float, required=True)
    parser.add_argument("--new-build", action="store_true", help="Mark project as a new build")
    parser.add_argument("--cn-codes", default="", help="Comma-separated 4-digit or 8-digit CN codes (e.g. 7604,7308)")
    parser.add_argument("--non-eu-import", action="store_true", help="Materials imported from outside the EU")
    parser.add_argument("--has-dopc", action="store_true", help="DoP&C documentation is present")
    parser.add_argument("--has-dpp-fields", action="store_true", help="Digital Product Passport fields are prepared")
    parser.add_argument("--has-epd", action="store_true", help="EN 15804+A2 EPD is present")
    parser.add_argument("--epd-ref", default="", help="Optional EPD document identifier")
    parser.add_argument("--out", help="Optional path to output JSON file")
    args = parser.parse_args()

    cn_list = [c.strip() for c in args.cn_codes.split(",") if c.strip()]
    result = evaluate_eu_readiness(
        building_type=args.building_type,
        useful_floor_area_m2=args.useful_floor_area_m2,
        new_build=args.new_build,
        cn_codes=cn_list,
        non_eu_import=args.non_eu_import,
        has_dopc=args.has_dopc,
        has_dpp_fields=args.has_dpp_fields,
        has_epd=args.has_epd,
        epd_reference=args.epd_ref or None,
    )
    payload = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
