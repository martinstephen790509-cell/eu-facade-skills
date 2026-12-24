# eu-facade-skills

Public-standards-only buildingSMART and European façade engineering screening skills for façade planners, architects, BIM coordinators, and BIPV module manufacturers.

Every script, template, and checklist in this repository is a 100% clean-room implementation built strictly from copyright-exempt European and German statutory texts (*amtliche Werke* under `§ 5 Abs. 1 UrhG`), open buildingSMART schemas (`IFC 4.3`, `IDS 1.0`, `BCF 2.1`), and textbook physical equations with user-supplied parameters. Zero proprietary hardware geometry, zero internal simulation models, and zero copied DIN/CEN standard tables are included.

Works with **Cursor**, **Claude Code**, **OpenAI Codex**, **Gemini CLI**, **GitHub Copilot**, and **OpenCode** (standard `skills/<skill-name>/SKILL.md` layout with PEP 723 standalone Python scripts).

---

## Included Skills (6 Clean-Room Modules)

| # | Skill | Script / Asset | Scope |
|---|---|---|---|
| 1 | [`ifc-facade-bay-extract`](skills/ifc-facade-bay-extract/SKILL.md) | `scripts/ifc_facade_extract.py` | Extracts exterior façade elements (`IfcWall`, IFC facade assembly elements, `IfcPlate`), gross areas, cardinal orientations, storey elevations, and building height from `IFC 4.3` models via `ifcopenshell`. |
| 2 | [`eu-facade-ids-check`](skills/eu-facade-ids-check/SKILL.md) | `templates/eu_facade_readiness.ids` + `scripts/run_ids_check.py` | Validates presence of façade fire-class, thermal transmittance (U-value), material, and EPD metadata fields against an XSD-valid buildingSMART `IDS 1.0` specification via `ifctester`. |
| 3 | [`de-facade-code-checklist`](skills/de-facade-code-checklist/SKILL.md) | `scripts/de_code_checklist.py` | Statutory `MBO` / `BayBO` *Gebäudeklasse* 1 to 5 and *Hochhaus* triage from building height and gross floor area, plus `abZ` / `aBG` vs `ZiE` permitting pathway checklist. |
| 4 | [`en1991-wind-zone-lookup`](skills/en1991-wind-zone-lookup/SKILL.md) | `scripts/wind_pressure_screen.py` | Deterministic Eurocode physical equation calculator (`q_p(z) = c_e(z) * 0.5 * rho * v_b^2`, `w_e = q_p(z) * c_pe`) accepting user-supplied parameters (`v_b0`, `c_dir`, `c_season`, `c_e_z`, `c_pe`). |
| 5 | [`eu-epbd-cpr-cbam-readiness`](skills/eu-epbd-cpr-cbam-readiness/SKILL.md) | `scripts/eu_reg_readiness.py` | Statutory documentation readiness checker for `EPBD (EU) 2024/1275 Art. 10` (31 Dec 2026 milestone), `EU CPR (EU) 2024/3110` (8 Jan 2027 milestone, DoP&C / Digital Product Passport), `EU CBAM (EU) 2023/956` (CN 7604 / 7610 / 7308 aluminium and steel reporting flags), and `EN 15804+A2` EPD presence. |
| 6 | [`bcf-facade-issues`](skills/bcf-facade-issues/SKILL.md) | `scripts/bcf_export.py` | Clean-room, zero-dependency Python stdlib `BCF 2.1` (`.bcf`) archive exporter turning JSON façade screening findings into valid topics for Revit, ArchiCAD, and Solibri. |

---

## Quickstart

### Run any standalone script with `uv` (PEP 723 inline dependencies)

```bash
# 1. Extract exterior facade bays from an IFC 4.3 model
uv run skills/ifc-facade-bay-extract/scripts/ifc_facade_extract.py --ifc model.ifc --out bays.json

# 2. Run buildingSMART IDS 1.0 metadata readiness check
uv run skills/eu-facade-ids-check/scripts/run_ids_check.py --ifc model.ifc --ids skills/eu-facade-ids-check/templates/eu_facade_readiness.ids --out ids_report.json

# 3. Statutory MBO/BayBO Gebaeudeklasse and permitting pathway checklist
uv run skills/de-facade-code-checklist/scripts/de_code_checklist.py --height-m 21.5 --gfa-m2 3200 --state BY --units 6

# 4. Eurocode wind velocity pressure equation with user-supplied parameters
uv run skills/en1991-wind-zone-lookup/scripts/wind_pressure_screen.py --vb0 22.5 --ce-z 2.1 --cpe -1.4

# 5. EU EPBD / CPR / CBAM / EPD statutory readiness checklist
uv run skills/eu-epbd-cpr-cbam-readiness/scripts/eu_reg_readiness.py --building-type non_residential --useful-floor-area-m2 2100 --new-build --cn-codes 7604,7308

# 6. Export JSON findings to a standard BCF 2.1 archive
uv run skills/bcf-facade-issues/scripts/bcf_export.py --in findings.json --out facade_review.bcf
```

### Run the verification suite locally

```bash
python scripts/check_ip_firewall.py
pytest -v
```

---

## Project-Specific Engineering Review

These scripts cover deterministic, public-standard screening steps. When a live commercial or timber-hybrid project requires integrated project-specific engineering analysis across `DIN 18516-1` rear-ventilation gap fire screening, wind anchor loads, BIPV yield modelling, and EU documentation triage, Tabernair UG (haftungsbeschränkt) offers Paid B2B consulting (§ 14 BGB), fixed-fee scope on direct request via https://cal.com/martinstephen79/30min:

- **Service overview:** https://www.tabernair.com/services
- **Scoping call:** https://cal.com/martinstephen79/30min

Tabernair UG is developing a ventilated building-integrated PV façade system (ventilated rainscreen, DIN 18516-1) designed to accept IEC 61215 / IEC 61730-qualified PV modules from different manufacturers. Tabernair UG's own fire work is pre-test physics modelling ahead of planned accredited laboratory testing; no full-scale system has been built or tested yet, and no laboratory test results are claimed.

---

## DIN / CEN Copyright Boundary (`§ 2 / § 5 Abs. 3 UrhG`)

All source citations are tracked in [`SOURCES.md`](SOURCES.md) and in each skill folder's `SOURCES.md`. Copyright-exempt statutory laws (*amtliche Werke*, `§ 5 Abs. 1 UrhG`) and open buildingSMART schemas are referenced directly. Paid technical standards published by DIN / DIN Media and CEN (`DIN 18516-1`, `DIN EN 1991-1-4/NA`, `EN 15804+A2`) are protected works and are never copied verbatim into this repository; scripts cite clause identifiers and accept user-supplied standard parameters from the user's own licensed copies.

---

## Engineering & Legal Notice

> **Engineering & Legal Notice:** All scripts, templates, and checklists in `eu-facade-skills` are informational screening tools built exclusively from public European standards and open schemas. They are provided "AS IS" under the MIT License without warranty of any kind. Outputs do not constitute a *Prüfzeugnis*, structural calculation (*Standsicherheitsnachweis*), fire-protection proof (*Brandschutznachweis*), or legal opinion. Under `Art. 61 BayBO` and equivalent German state building codes (*Landesbauordnungen*), formal design and building-authority submissions remain solely with the project's authorised designer (*Bauvorlageberechtigter*) and appointed checking engineers (*Prüfsachverständige*). Publication of this repository and any reference to Tabernair UG services are non-binding information and do not constitute a binding offer under `§ 145 BGB`.
>
> No Patent License: The MIT License applies solely to the copyright in the scripts, templates, and documentation in this repository. Pending patent applications for Tabernair's façade system are personally owned by Dr Martin Stephen and exclusively licensed to Tabernair UG (haftungsbeschränkt). Nothing in this repository grants, by implication, estoppel, or otherwise, any license under any patent, patent application, or proprietary hardware right of Dr Martin Stephen or Tabernair UG (haftungsbeschränkt). See [PATENT_NOTICE.md](PATENT_NOTICE.md).
>
> To the extent governed by German law, liability is limited to intent (Vorsatz) and gross negligence (grobe Fahrlässigkeit) pursuant to §§ 521, 523, 524 BGB; mandatory statutory liability for injury to life, body, or health remains unaffected.

---

## Acknowledgements

This repository is a 100% clean-room implementation. Editorial credit to Chuong Ho's open-source `chuongmep/bim-skills` repository as inspiration for the modular, agent BIM skill directory pattern.

---

## Corporate Imprint (`§ 35a GmbHG` / `§ 5 DDG`)

Tabernair UG (haftungsbeschränkt) · Möhrendorfer Straße 22a, 91056 Erlangen, Germany · Amtsgericht Fürth, HRB 22821 · Geschäftsführer: Martin Stephen · USt-IdNr.: DE479090841 · Contact: martin_stephen79@tabernair.com | +49 151 70062826 · Imprint: https://www.tabernair.com/impressum · Privacy: https://tabernair.com/privacy

---

## Coupled Facade Physics (Flagship Technical Monograph Series)

Open-access companion briefs, worked benchmark tables, and BibTeX citations for Dr Martin Stephen's technical monograph series *Coupled Facade Physics* (Tabernair UG (haftungsbeschränkt), Erlangen, Germany):

- **Issue #1 (24 December 2026):** [The 100 cm²/m Trap: Why Europe's Fire-Barrier Rules Are Quietly Cooking Perovskite and Silicon BIPV Facades, and How Coupled Physics Fixes the 30-Year Balance Sheet](publications/coupled-facade-physics/issue-01-the-100-cm2m-trap.md) | [Canonical Publication on Substack](https://tabernair.substack.com/p/the-100-cmm-trap-why-europes-fire?utm_source=github&utm_medium=organic&utm_campaign=cfp_issue_01)

### Open Reproducibility Challenge #01 (90-Day Laboratory & Code-Committee Benchmark)

A neutral, pre-competitive technical baseline inviting national laboratories, universities, and CEN/ISO committees to independently reproduce or test the Issue #1 100 cm²/m thermal-choking benchmark toward a unified European and global coupled fire-and-thermal facade testing framework:

- **Challenge Brief & Rules:** [`challenges/open-reproducibility-challenge-01/README.md`](challenges/open-reproducibility-challenge-01/README.md)
- **Zero-Dependency Verification Script:** [`challenges/open-reproducibility-challenge-01/verify_issue01_benchmark.py`](challenges/open-reproducibility-challenge-01/verify_issue01_benchmark.py)
- **Public Verification Ledger:** [`challenges/open-reproducibility-challenge-01/VERIFICATION_LEDGER.md`](challenges/open-reproducibility-challenge-01/VERIFICATION_LEDGER.md)

### Coupled Facade Physics 101 to 601 (University & Graduate Syllabus Hub)

Open-access undergraduate, MSc, PhD, and professional engineering curriculum outlines and exam-grade problem sets (complete worked derivations and solution notebooks on [Substack](https://tabernair.substack.com/p/the-100-cmm-trap-why-europes-fire?utm_source=github&utm_medium=readme_syllabus&utm_campaign=cfp_courses); verified student/PhD academic access via `desk@tabernair.com` from a university email):

- **Six-Module Syllabus Hub (CFP-101 to CFP-601):** [`courses/coupled-facade-physics-syllabus/README.md`](courses/coupled-facade-physics-syllabus/README.md)
- **Module 01 Problem Set (The 100 cm²/m Trap):** [`courses/coupled-facade-physics-syllabus/MODULE_01_100CM2M_TRAP_PROBLEM_SET.md`](courses/coupled-facade-physics-syllabus/MODULE_01_100CM2M_TRAP_PROBLEM_SET.md)
