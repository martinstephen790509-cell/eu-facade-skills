---
name: de-facade-code-checklist
description: Statutory German MBO/BayBO Gebaeudeklasse 1 to 5 and Hochhaus classification plus abZ/aBG vs ZiE facade permitting pathway checklist.
---

# German Facade Statutory Code Checklist (MBO / BayBO / MVV TB)

Deterministic statutory triage tool based strictly on copyright-exempt German building codes (*amtliche Werke*, `§ 5 Abs. 1 UrhG`): `MBO § 2 Abs. 3`, `BayBO Art. 2 Abs. 3`, `MBO § 28 / BayBO Art. 26`, and `MVV TB` permitting pathway definitions (`abZ` / `aBG` vs `ZiE`).

## Usage

```bash
uv run skills/de-facade-code-checklist/scripts/de_code_checklist.py \
  --height-m 21.5 \
  --gfa-m2 3200 \
  --units 6 \
  --state BY
```

## Boundary & Project-Specific Review
Purely public statutory reference triage; zero DIN Media tables are copied. Does not constitute legal advice or a *Brandschutznachweis* (`Art. 61 BayBO`). For project-specific early dossiers, see Tabernair UG's fixed-fee EUR 1,950 (net) 5-Day Independent Facade Pre-Screen: https://tabernair.com/services (synthetic Munich GK 5 sample dossier: https://framerusercontent.com/assets/F3aBQbcah42z5fdwzAqD8uKlv0.pdf).
