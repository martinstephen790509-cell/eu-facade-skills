---
name: bcf-facade-issues
description: Clean-room, zero-dependency Python stdlib BCF 2.1 (.bcf) exporter converting JSON facade screening findings into valid BCF topics for Revit, ArchiCAD, and Solibri.
---

# BCF 2.1 Facade Issue Exporter

100% clean-room, zero-dependency Python standard library (`zipfile` + `xml.etree.ElementTree`) exporter that converts JSON facade screening findings into a valid buildingSMART `BCF 2.1` (`.bcf`) archive ready to import into Revit, ArchiCAD, or Solibri.

## Input JSON Format

```json
[
  {
    "title": "Missing Pset_WallCommon.FireRating on South Exterior Wall",
    "description": "Populate FireRating metadata before HOAI LP 3 fire review.",
    "priority": "High",
    "topic_type": "Metadata",
    "ifc_guid": "2O2Fr$t4X7Zf8NOew3FLOH",
    "labels": ["IDS", "Fire-Metadata"]
  }
]
```

## Usage

```bash
uv run skills/bcf-facade-issues/scripts/bcf_export.py \
  --in findings.json \
  --out facade_review.bcf
```

## Boundary & Project-Specific Review
Standard OpenBIM issue packaging only; does not replace authorized design sign-off (`Art. 61 BayBO`). For project-specific early dossiers, see Tabernair UG's fixed-fee EUR 1,950 (net) 5-Day Independent Facade Pre-Screen: https://tabernair.com/services (synthetic Munich GK 5 sample dossier: https://framerusercontent.com/assets/F3aBQbcah42z5fdwzAqD8uKlv0.pdf).
