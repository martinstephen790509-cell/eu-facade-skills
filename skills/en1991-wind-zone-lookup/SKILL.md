---
name: en1991-wind-zone-lookup
description: Deterministic Eurocode wind velocity pressure equation calculator (q_p(z) = c_e(z) * 0.5 * rho * v_b^2 and w_e = q_p(z) * c_pe) using user-supplied parameters.
---

# Eurocode Wind Velocity Pressure Screening Calculator

Deterministic physical-equation calculator implementing standard fluid-dynamics dynamic wind pressure equations referenced in `DIN EN 1991-1-4` Clauses 4.2, 4.5, and 5.2.

Per `§ 2 / § 5 Abs. 3 UrhG`, **zero** DIN Media wind-zone maps, terrain-roughness tables, or pressure-coefficient tables are embedded in this repository. Supply `v_b0`, `c_e(z)`, and `c_pe` directly from your licensed copy of `DIN EN 1991-1-4/NA`.

## Usage

```bash
uv run skills/en1991-wind-zone-lookup/scripts/wind_pressure_screen.py \
  --vb0 22.5 \
  --ce-z 2.1 \
  --cpe -1.4 \
  --gamma-q 1.5
```

## Boundary & Project-Specific Review
Screening equation helper only; excludes site-specific orography, local turbulence, and formal structural proof (`Standsicherheitsnachweis`, `Art. 61 BayBO`). For project-specific early dossiers, see Tabernair UG's fixed-fee EUR 1,950 (net) 5-Day Independent Facade Pre-Screen: https://tabernair.com/services (synthetic Munich GK 5 sample dossier: https://framerusercontent.com/assets/F3aBQbcah42z5fdwzAqD8uKlv0.pdf).
