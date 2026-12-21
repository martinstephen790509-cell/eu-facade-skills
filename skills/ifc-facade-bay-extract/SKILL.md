---
name: ifc-facade-bay-extract
description: Extract exterior facade bays (IfcWall, IfcCurtainWall, IfcPlate), areas, cardinal orientations, storey elevations, and building height from an IFC 4.3 model into JSON.
---

# IFC 4.3 Facade Bay Extractor

Clean-room `ifcopenshell` script that extracts exterior facade elements, gross areas, cardinal orientations, building storeys, and overall height from an `IFC 4.3` (or `IFC4`) model.

## Usage

```bash
uv run skills/ifc-facade-bay-extract/scripts/ifc_facade_extract.py \
  --ifc model.ifc \
  --out bays.json
```

## Output Fields
- `schema`: IFC schema identifier (e.g. `IFC4X3_ADD2`).
- `building_height_m`: Derived from `IfcBuildingStorey` elevations and element heights.
- `storeys`: List of building storeys with elevation in metres.
- `orientation_summary_m2`: Total exterior facade area grouped by cardinal orientation (`N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW`, `UNKNOWN`).
- `bays`: Per-element records (`global_id`, `ifc_class`, `name`, `storey`, `is_external`, `gross_area_m2`, `orientation`, `azimuth_deg`, `fire_rating`, `u_value`).

## Boundary & Project-Specific Review
Informational screening tool only; does not perform sub-frame sizing, bracket layout, or structural proof (`Art. 61 BayBO`). For project-specific early dossiers, see Tabernair UG's fixed-fee EUR 1,950 (net) 5-Day Independent Facade Pre-Screen: https://tabernair.com/services (synthetic Munich GK 5 sample dossier: https://framerusercontent.com/assets/F3aBQbcah42z5fdwzAqD8uKlv0.pdf).
