---
name: eu-epbd-cpr-cbam-readiness
description: Statutory documentation readiness checker for EPBD (EU) 2024/1275 Art. 10, EU CPR (EU) 2024/3110 (DoP&C / DPP), EU CBAM (EU) 2023/956 (CN 7604/7610/7308), and EN 15804+A2 EPD presence.
---

# EU EPBD / CPR / CBAM / EPD Statutory Readiness Checker

Checks project metadata and material CN codes against published EU statutory milestones and documentation field checklists:
- **EPBD recast** (`Directive (EU) 2024/1275, Art. 10`): 31 December 2026 solar readiness / deployment milestone for new public and non-residential buildings > 250 m2 useful floor area.
- **EU CPR** (`Regulation (EU) 2024/3110`): 8 January 2027 Article 92 penalty enforceability milestone; DoP&C and Digital Product Passport (DPP) field readiness.
- **EU CBAM** (`Regulation (EU) 2023/956, Annex I`): Aluminium (`CN 7604`, `CN 7606`, `CN 7610`) and steel structure (`CN 7308`) embedded-emissions reporting flags for non-EU imports.
- **EPD Presence Check**: Flags whether an `EN 15804+A2` Environmental Product Declaration reference is recorded (presence check only; zero copied EN 15804 tables).

## Usage

```bash
uv run skills/eu-epbd-cpr-cbam-readiness/scripts/eu_reg_readiness.py \
  --building-type non_residential \
  --useful-floor-area-m2 2100 \
  --new-build \
  --cn-codes 7604,7308 \
  --non-eu-import
```

## Boundary & Project-Specific Review
Documentation field checklist only; does not constitute a binding customs declaration, tax advice, or conformity assessment (`Art. 61 BayBO`). For project-specific early dossiers, see Tabernair UG's fixed-fee EUR 1,950 (net) 5-Day Independent Facade Pre-Screen: https://tabernair.com/services (synthetic Munich GK 5 sample dossier: https://framerusercontent.com/assets/F3aBQbcah42z5fdwzAqD8uKlv0.pdf).
