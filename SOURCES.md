# Public Source Verification Log (`eu-facade-skills`)

Every script, checklist item, schema template, and equation in `eu-facade-skills` is traced to a public source below. Per `§ 2` and `§ 5 Abs. 1, 3 UrhG` (German Copyright Act):

1. **Copyright-exempt statutory works (*amtliche Werke*, `§ 5 Abs. 1 UrhG`):** Official EU directives, EU regulations, German federal/state building laws, and official administrative technical rules may be referenced and summarized directly.
2. **Open industry schemas:** buildingSMART International specifications (`IFC 4.3`, `IDS 1.0`, `BCF 2.1`) are published under open specification terms.
3. **Protected DIN / DIN Media / CEN standards (`§ 2 / § 5 Abs. 3 UrhG`):** Paid technical standards (`DIN 18516-1`, `DIN EN 1991-1-4/NA`, `EN 15804+A2`) are **NOT** copied into this repository. Skills cite clause numbers only, apply textbook physical equations, and require user-supplied parameters read from the practitioner's own licensed copy of the standard.

---

## Skill-by-Skill Public Source Matrix

| Skill | Legal Category | Exact Public Source / Schema Reference | Parameter Boundary |
|---|---|---|---|
| `ifc-facade-bay-extract` | Open Schema | buildingSMART `IFC 4.3.2.0` (`IfcWall`, `IfcCurtainWall`, `IfcPlate`, `IfcBuildingStorey`, `Pset_WallCommon.IsExternal`) via `ifcopenshell` | Reads geometry and standard property sets from user-supplied `.ifc` file only. |
| `eu-facade-ids-check` | Open Schema | buildingSMART `IDS 1.0` XML Schema (`http://standards.buildingsmart.org/IDS`, `ids_10.xsd`) validated via `ifctester` | Checks presence of generic metadata attributes/properties only; zero DIN/EN table values embedded. |
| `de-facade-code-checklist` | *Amtliche Werke* (`§ 5 Abs. 1 UrhG`) | `MBO` (Musterbauordnung) `§ 2 Abs. 3` (Gebäudeklassen 1 to 5, height thresholds 7 m / 13 m / 22 m, unit area 400 m²), `§ 2 Abs. 4 Nr. 1` (Hochhaus > 22 m), `§ 16a` / `§ 17` / `§ 20` (`aBG` / `abZ` / `ZiE`), `§ 28` (Außenwände); `BayBO` `Art. 2 Abs. 3`, `Art. 2 Abs. 4 Nr. 1`, `Art. 26`, `Art. 61`; `MVV TB` (DIBt official administrative publication) | Statutory thresholds and permitting pathway definitions only. Cites `DIN 18516-1` by identifier only without reproducing standard text or tables. |
| `en1991-wind-zone-lookup` | Textbook Physics + Clause Pointer | Standard fluid-dynamics dynamic pressure equation `q_b = 0.5 * rho * v_b^2`, `v_b = c_dir * c_season * v_b0`, `q_p(z) = c_e(z) * q_b`, `w_e = q_p(z) * c_pe` (referencing `DIN EN 1991-1-4` Clauses 4.2, 4.5, 5.2 by identifier) | **Zero** DIN Media wind-zone tables, terrain-roughness tables, or `c_pe` tables embedded. All numeric parameters (`v_b0`, `c_e(z)`, `c_pe`) are user-supplied CLI/JSON inputs. |
| `eu-epbd-cpr-cbam-readiness` | *Amtliche Werke* (`§ 5 Abs. 1 UrhG`) | Directive (EU) 2024/1275 (`EPBD` recast) Art. 10 (31 Dec 2026 solar readiness milestone for new public and non-residential buildings > 250 m² useful floor area); Regulation (EU) 2024/3110 (`EU CPR`) Art. 15, Art. 75-78 (DoP&C and Digital Product Passport), Art. 92 (8 Jan 2027 penalty enforceability); Regulation (EU) 2023/956 (`EU CBAM`) Annex I CN codes `7604`, `7610` (aluminium) and `7308` (steel structures) | Statutory field-presence and milestone checklist only. Cites `EN 15804+A2` by identifier only (presence check for EPD document metadata, zero copied EN 15804 tables). |
| `bcf-facade-issues` | Open Schema | buildingSMART `BCF 2.1` XML Specification (`bcf.version`, `markup.bcf`, `viewpoint.bcfv`) implemented cleanly with Python stdlib `zipfile` and `xml.etree.ElementTree` | Standard open XML container format only; zero third-party code copied. |

---

## Verification Statement

All six skills were authored clean-room in December 2026 with zero code copied from external repositories and zero verbatim DIN/CEN standard text, figures, or tables.
