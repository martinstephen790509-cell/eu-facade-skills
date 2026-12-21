#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "ifcopenshell>=0.8.0",
# ]
# ///
"""Extract exterior facade bays, areas, orientations, storeys, and height from an IFC file.

Clean-room implementation using buildingSMART IFC 4.3 schemas via ifcopenshell.
Informational screening output only; not a structural or fire-protection proof (Art. 61 BayBO).
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import ifcopenshell
import ifcopenshell.util.element as ifc_element
import ifcopenshell.util.placement as ifc_placement

NOTICE = (
    "Informational screening output under MIT License (AS IS, no warranty). "
    "Not a Pruefzeugnis, structural proof, or fire-protection proof (Art. 61 BayBO; section 145 BGB)."
)

FACADE_CLASSES = ("IfcWall", "IfcCurtainWall", "IfcPlate")


def azimuth_to_cardinal(azimuth_deg: float | None) -> str:
    if azimuth_deg is None:
        return "UNKNOWN"
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    idx = int(((azimuth_deg % 360.0) + 22.5) // 45.0) % 8
    return dirs[idx]


def extract_azimuth_deg(element: Any) -> float | None:
    """Compute exterior normal azimuth (0=N, 90=E, 180=S, 270=W) from local placement matrix."""
    placement = getattr(element, "ObjectPlacement", None)
    if placement is None:
        return None
    try:
        mat = ifc_placement.get_local_placement(placement)
        # Local Y axis of wall placement is typically normal to the wall plane in IFC
        nx = float(mat[0][1])
        ny = float(mat[1][1])
        if abs(nx) < 1e-9 and abs(ny) < 1e-9:
            return None
        # North = +Y (0 deg), East = +X (90 deg)
        angle = math.degrees(math.atan2(nx, ny)) % 360.0
        return round(angle, 1)
    except Exception:
        return None


def extract_area_m2(psets: dict[str, dict[str, Any]], qtos: dict[str, dict[str, Any]]) -> float | None:
    for qto_name in (
        "Qto_WallBaseQuantities",
        "Qto_CurtainWallBaseQuantities",
        "Qto_PlateBaseQuantities",
        "BaseQuantities",
    ):
        qto = qtos.get(qto_name) or psets.get(qto_name)
        if isinstance(qto, dict):
            for key in ("GrossSideArea", "NetSideArea", "GrossArea", "NetArea", "Area"):
                val = qto.get(key)
                if isinstance(val, (int, float)) and val > 0:
                    return round(float(val), 2)
    return None


def extract_common_props(psets: dict[str, dict[str, Any]], ifc_class: str) -> tuple[bool | None, str | None, float | None]:
    pset_candidates = (
        f"Pset_{ifc_class.replace('Ifc', '')}Common",
        "Pset_WallCommon",
        "Pset_CurtainWallCommon",
        "Pset_PlateCommon",
    )
    is_external: bool | None = None
    fire_rating: str | None = None
    u_value: float | None = None

    for name in pset_candidates:
        pset = psets.get(name)
        if not isinstance(pset, dict):
            continue
        if is_external is None and "IsExternal" in pset and isinstance(pset["IsExternal"], bool):
            is_external = pset["IsExternal"]
        if fire_rating is None and pset.get("FireRating") is not None:
            fire_rating = str(pset["FireRating"])
        if u_value is None and isinstance(pset.get("ThermalTransmittance"), (int, float)):
            u_value = round(float(pset["ThermalTransmittance"]), 3)

    return is_external, fire_rating, u_value


def extract_facade_bays(ifc_path: str | Path, include_unknown: bool = False) -> dict[str, Any]:
    model = ifcopenshell.open(str(ifc_path))

    storeys_raw = model.by_type("IfcBuildingStorey")
    storeys: list[dict[str, Any]] = []
    elevations: list[float] = []
    for st in storeys_raw:
        elev = getattr(st, "Elevation", None)
        elev_val = round(float(elev), 3) if isinstance(elev, (int, float)) else 0.0
        elevations.append(elev_val)
        storeys.append(
            {
                "global_id": st.GlobalId,
                "name": st.Name or "",
                "elevation_m": elev_val,
            }
        )
    storeys.sort(key=lambda s: s["elevation_m"])

    # Estimate building height from storey elevations (+ nominal 3.5 m top storey if >= 2 storeys)
    if len(elevations) >= 2:
        sorted_e = sorted(elevations)
        avg_floor = (sorted_e[-1] - sorted_e[0]) / (len(sorted_e) - 1)
        building_height_m = round((sorted_e[-1] - sorted_e[0]) + avg_floor, 2)
    elif len(elevations) == 1:
        building_height_m = 3.5
    else:
        building_height_m = 0.0

    bays: list[dict[str, Any]] = []
    orientation_summary: dict[str, float] = {}
    total_area_m2 = 0.0

    for ifc_class in FACADE_CLASSES:
        for elem in model.by_type(ifc_class):
            psets = ifc_element.get_psets(elem, psets_only=True)
            qtos = ifc_element.get_psets(elem, qtos_only=True)
            is_ext, fire_rating, u_value = extract_common_props(psets, ifc_class)

            if is_ext is False:
                continue
            if is_ext is None and ifc_class != "IfcCurtainWall" and not include_unknown:
                continue

            area_m2 = extract_area_m2(psets, qtos)
            az_deg = extract_azimuth_deg(elem)
            cardinal = azimuth_to_cardinal(az_deg)

            container = ifc_element.get_container(elem)
            storey_name = getattr(container, "Name", "") if container else ""

            if area_m2 is not None:
                total_area_m2 += area_m2
                orientation_summary[cardinal] = round(orientation_summary.get(cardinal, 0.0) + area_m2, 2)

            bays.append(
                {
                    "global_id": elem.GlobalId,
                    "ifc_class": ifc_class,
                    "name": elem.Name or "",
                    "storey": storey_name,
                    "is_external": is_ext if is_ext is not None else True,
                    "gross_area_m2": area_m2,
                    "azimuth_deg": az_deg,
                    "orientation": cardinal,
                    "fire_rating": fire_rating,
                    "u_value": u_value,
                }
            )

    return {
        "notice": NOTICE,
        "source_file": str(Path(ifc_path).name),
        "schema": model.schema,
        "storey_count": len(storeys),
        "building_height_m": building_height_m,
        "storeys": storeys,
        "bay_count": len(bays),
        "total_exterior_area_m2": round(total_area_m2, 2),
        "orientation_summary_m2": orientation_summary,
        "bays": bays,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract exterior facade bays from an IFC 4.3 model.")
    parser.add_argument("--ifc", required=True, help="Path to input .ifc model")
    parser.add_argument("--out", help="Optional path to output JSON file")
    parser.add_argument(
        "--include-unknown",
        action="store_true",
        help="Include walls/plates whose IsExternal property is unset",
    )
    args = parser.parse_args()

    result = extract_facade_bays(args.ifc, include_unknown=args.include_unknown)
    payload = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
