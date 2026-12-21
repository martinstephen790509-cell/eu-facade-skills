---
name: eu-facade-ids-check
description: Validate IFC 4.3 facade fire-class, thermal transmittance (U-value), material, and EPD metadata presence against an XSD-valid buildingSMART IDS 1.0 template.
---

# EU Facade Metadata Readiness Check (buildingSMART IDS 1.0)

Validates that exterior facade elements in an `IFC 4.3` model carry the minimum metadata fields needed for early-stage European facade screening (fire rating, thermal transmittance U-value, material assignment, and EPD GWP indicator) using an XSD-valid buildingSMART `IDS 1.0` file.

## Usage

```bash
uv run skills/eu-facade-ids-check/scripts/run_ids_check.py \
  --ifc model.ifc \
  --ids skills/eu-facade-ids-check/templates/eu_facade_readiness.ids \
  --out ids_report.json
```

## Boundary & Project-Specific Review
Metadata presence audit only; does not issue fire ratings, material approvals, or code compliance sign-off (`Art. 61 BayBO`). For project-specific early dossiers, see Tabernair UG's fixed-fee EUR 1,950 (net) 5-Day Independent Facade Pre-Screen: https://tabernair.com/services (synthetic Munich GK 5 sample dossier: https://framerusercontent.com/assets/F3aBQbcah42z5fdwzAqD8uKlv0.pdf).
