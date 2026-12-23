#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Statutory German MBO / BayBO Gebaeudeklasse 1-5 & facade permitting pathway checklist.

Built strictly from copyright-exempt German statutory building codes (amtliche Werke, section 5 Abs. 1 UrhG).
Zero DIN Media standard text or tables are reproduced. Informational screening only (Art. 61 BayBO).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

NOTICE = (
    "Informational statutory triage under MIT License (AS IS, no warranty). "
    "Not a Brandschutznachweis, Pruefzeugnis, or legal opinion (Art. 61 BayBO; section 145 BGB)."
)

STATE_SOLAR_STATUTES = {
    "BY": "Art. 44a BayBO (Bavaria Solarpflicht for non-residential roofs/envelopes)",
    "BW": "section 23 KlimaG BW (Baden-Wuerttemberg PV obligation)",
    "BE": "Solargesetz Berlin (Berlin PV obligation)",
    "NW": "section 42a BauO NRW (North Rhine-Westphalia PV obligation)",
    "HH": "HmbKliSchG (Hamburg PV obligation)",
}


def classify_gebaeudeklasse(
    height_m: float,
    gfa_m2: float,
    units: int = 2,
    freestanding: bool = False,
) -> dict[str, Any]:
    """Classify Gebaeudeklasse per MBO section 2 Abs. 3 / BayBO Art. 2 Abs. 3.

    Note: In German building law, height_m is the statutory height of the finished floor
    of the highest habitable storey above mean ground level (Fussbodenoberkante des
    hoechstgelegenen Geschosses, in dem ein Aufenthaltsraum moeglich ist).
    """
    if height_m < 0 or gfa_m2 < 0 or units < 1:
        raise ValueError("height_m >= 0, gfa_m2 >= 0, and units >= 1 are required.")

    is_hochhaus = height_m > 22.0
    max_unit_area_m2 = gfa_m2 / units

    if is_hochhaus:
        gk = "GK 5 (Hochhaus / Sonderbau)"
        statutory_ref = "MBO section 2 Abs. 3 Nr. 5 & Abs. 4 Nr. 1 / BayBO Art. 2 Abs. 3 Nr. 5 & Abs. 4 Nr. 1"
    elif height_m <= 7.0 and units <= 2 and gfa_m2 <= 400.0:
        if freestanding:
            gk = "GK 1"
            statutory_ref = "MBO section 2 Abs. 3 Nr. 1 / BayBO Art. 2 Abs. 3 Nr. 1"
        else:
            gk = "GK 2"
            statutory_ref = "MBO section 2 Abs. 3 Nr. 2 / BayBO Art. 2 Abs. 3 Nr. 2"
    elif height_m <= 7.0:
        gk = "GK 3"
        statutory_ref = "MBO section 2 Abs. 3 Nr. 3 / BayBO Art. 2 Abs. 3 Nr. 3"
    elif height_m <= 13.0 and max_unit_area_m2 <= 400.0:
        gk = "GK 4"
        statutory_ref = "MBO section 2 Abs. 3 Nr. 4 / BayBO Art. 2 Abs. 3 Nr. 4"
    else:
        gk = "GK 5"
        statutory_ref = "MBO section 2 Abs. 3 Nr. 5 / BayBO Art. 2 Abs. 3 Nr. 5"

    return {
        "gebaeudeklasse": gk,
        "is_hochhaus": is_hochhaus,
        "statutory_reference": statutory_ref,
        "input_height_m": height_m,
        "input_gfa_m2": gfa_m2,
        "input_units": units,
        "estimated_avg_unit_area_m2": round(max_unit_area_m2, 1),
    }


def build_facade_checklist(
    height_m: float,
    gfa_m2: float,
    units: int = 2,
    freestanding: bool = False,
    state: str = "BY",
    has_bipv: bool = True,
    ventilated_rainscreen: bool = True,
) -> dict[str, Any]:
    classification = classify_gebaeudeklasse(height_m, gfa_m2, units, freestanding)
    gk = classification["gebaeudeklasse"]
    high_fire_tier = gk.startswith("GK 4") or gk.startswith("GK 5")
    state_code = state.upper()

    checklist: list[dict[str, str]] = [
        {
            "item": "Exterior wall fire-propagation statutory requirement",
            "basis": "MBO section 28 Abs. 3 / BayBO Art. 26 Abs. 3",
            "status_note": (
                "Heightened exterior wall surface and cladding fire requirements apply in GK 4, GK 5, and Hochhaus; "
                "verify non-combustible cladding/sub-structure requirements and ventilated air gap fire-stop triggers with the "
                "project's Brandschutzplaner."
                if high_fire_tier
                else "Standard GK 1-3 exterior wall requirements; verify local boundary distances and state LBO."
            ),
        },
        {
            "item": "Ventilated rainscreen technical rule pointer",
            "basis": "MVV TB reference to DIN 18516-1 (consult licensed standard copy)",
            "status_note": (
                "Verify ventilated air gap fire-barrier spacing, sub-frame thermal expansion, and anchor verification "
                "against the practitioner's licensed copy of DIN 18516-1 and current MVV TB."
                if ventilated_rainscreen
                else "Not flagged as a ventilated rainscreen assembly."
            ),
        },
        {
            "item": "Permitting pathway triage (abZ / aBG vs ZiE)",
            "basis": "MBO sections 16a, 17, 20 / BayBO Arts. 15-20 / MVV TB",
            "status_note": (
                "Confirm whether all facade BIPV modules, laminated glass components, and sub-frame connections "
                "hold applicable CE/hEN declarations or DIBt abZ/aBG; if a project-specific deviation exists, "
                "plan lead time for a Zustimmung im Einzelfall (ZiE) with the supreme state building authority."
                if has_bipv
                else "Confirm standard CE/hEN or DIBt abZ/aBG coverage for cladding and sub-structure."
            ),
        },
    ]

    if classification["is_hochhaus"]:
        checklist.append(
            {
                "item": "High-rise special building rule (Hochhaus / MHHR)",
                "basis": "MBO section 2 Abs. 4 Nr. 1 / Muster-Hochhaus-Richtlinie (MHHR)",
                "status_note": (
                    "Building exceeds 22 m statutory height; Sonderbau rules and state high-rise directive "
                    "apply, including stricter non-combustibility requirements for exterior wall assemblies."
                ),
            }
        )

    if state_code in STATE_SOLAR_STATUTES:
        checklist.append(
            {
                "item": f"State Solarpflicht check ({state_code})",
                "basis": STATE_SOLAR_STATUTES[state_code],
                "status_note": "Verify state-level PV mandate triggers and facade BIPV creditability for this building type.",
            }
        )

    return {
        "notice": NOTICE,
        "state": state_code,
        "classification": classification,
        "permitting_pathways": {
            "regulated_standard": "CE marking under hEN / MVV TB technical rules (no separate DIBt approval needed if within scope)",
            "non_regulated_serial": "DIBt abZ (allgemeine bauaufsichtliche Zulassung) and/or aBG (allgemeine Bauartgenehmigung)",
            "project_specific": "ZiE (Zustimmung im Einzelfall) / vBG (vorhabenbezogene Bauartgenehmigung) via state authority",
        },
        "checklist": checklist,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="German MBO/BayBO facade statutory triage checklist.")
    parser.add_argument("--height-m", type=float, required=True, help="Statutory building height (m)")
    parser.add_argument("--gfa-m2", type=float, required=True, help="Gross floor area (m2)")
    parser.add_argument("--units", type=int, default=2, help="Number of usage units (Nutzungseinheiten)")
    parser.add_argument("--freestanding", action="store_true", help="Building is freestanding (freistehend)")
    parser.add_argument("--state", default="BY", help="German federal state code (e.g. BY, BW, BE, NW, HH)")
    parser.add_argument("--no-bipv", action="store_true", help="Exclude BIPV permitting notes")
    parser.add_argument("--no-vhf", action="store_true", help="Exclude ventilated rainscreen notes")
    parser.add_argument("--out", help="Optional path to output JSON file")
    args = parser.parse_args()

    result = build_facade_checklist(
        height_m=args.height_m,
        gfa_m2=args.gfa_m2,
        units=args.units,
        freestanding=args.freestanding,
        state=args.state,
        has_bipv=not args.no_bipv,
        ventilated_rainscreen=not args.no_vhf,
    )
    payload = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
