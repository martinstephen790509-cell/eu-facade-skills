#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "ifcopenshell>=0.8.0",
#   "ifctester>=0.8.0",
# ]
# ///
"""Run buildingSMART IDS 1.0 facade metadata readiness validation against an IFC model.

Clean-room wrapper around ifctester. Informational metadata check only (Art. 61 BayBO).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import ifcopenshell
from ifctester import ids

NOTICE = (
    "Informational metadata audit under MIT License (AS IS, no warranty). "
    "Does not issue fire ratings, approvals, or code compliance sign-off (Art. 61 BayBO; section 145 BGB)."
)

DEFAULT_IDS = Path(__file__).resolve().parent.parent / "templates" / "eu_facade_readiness.ids"


def run_ids_validation(ifc_path: str | Path, ids_path: str | Path = DEFAULT_IDS) -> dict[str, Any]:
    spec = ids.open(str(ids_path), validate=True)
    model = ifcopenshell.open(str(ifc_path))
    spec.validate(model)

    spec_results: list[dict[str, Any]] = []
    total_failed_checks = 0

    for item in spec.specifications:
        failed_entities: list[dict[str, str]] = []
        passed_count = len(getattr(item, "passed_entities", []))
        for elem in getattr(item, "failed_entities", []):
            failed_entities.append(
                {
                    "global_id": getattr(elem, "GlobalId", ""),
                    "ifc_class": elem.is_a(),
                    "name": getattr(elem, "Name", "") or "",
                }
            )
        total_failed_checks += len(failed_entities)
        spec_results.append(
            {
                "name": item.name,
                "status": "PASS" if item.status else "FAIL",
                "applicable_count": len(getattr(item, "applicable_entities", [])),
                "passed_count": passed_count,
                "failed_count": len(failed_entities),
                "failed_entities": failed_entities,
            }
        )

    return {
        "notice": NOTICE,
        "ifc_file": str(Path(ifc_path).name),
        "ids_file": str(Path(ids_path).name),
        "ids_xsd_valid": True,
        "overall_status": "PASS" if total_failed_checks == 0 else "FAIL",
        "total_failed_entity_checks": total_failed_checks,
        "specifications": spec_results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate IFC facade metadata against IDS 1.0.")
    parser.add_argument("--ifc", required=True, help="Path to input .ifc model")
    parser.add_argument("--ids", default=str(DEFAULT_IDS), help="Path to IDS 1.0 XML file")
    parser.add_argument("--out", help="Optional path to output JSON report")
    args = parser.parse_args()

    result = run_ids_validation(args.ifc, args.ids)
    payload = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
