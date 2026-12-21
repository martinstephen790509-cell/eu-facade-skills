"""End-to-end verification suite for all 6 clean-room skills and the IP firewall."""

from __future__ import annotations

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import ifcopenshell
import ifcopenshell.api
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


def _run_script(script_rel: str, args: list[str]) -> subprocess.CompletedProcess[str]:
    script_path = REPO_ROOT / script_rel
    return subprocess.run(
        [sys.executable, str(script_path), *args],
        capture_output=True,
        text=True,
        check=True,
    )


@pytest.fixture()
def synthetic_ifc_model(tmp_path: Path) -> Path:
    """Create a synthetic 6-storey IFC 4.3 test model in tmp_path."""
    model = ifcopenshell.api.run("project.create_file", version="IFC4X3_ADD2")
    project = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcProject", name="Synthetic Munich GK5")
    ifcopenshell.api.run("unit.assign_unit", model)

    site = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcSite", name="Site")
    building = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuilding", name="Building")
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=project, products=[site])
    ifcopenshell.api.run("aggregate.assign_object", model, relating_object=site, products=[building])

    storeys = []
    for idx in range(6):
        st = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcBuildingStorey", name=f"L{idx}")
        st.Elevation = float(idx * 3.5)
        ifcopenshell.api.run("aggregate.assign_object", model, relating_object=building, products=[st])
        storeys.append(st)

    # Compliant exterior wall (has FireRating, ThermalTransmittance, Material, EPD GWP)
    wall_ok = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcWall", name="South_Wall_OK")
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storeys[0], products=[wall_ok])
    pset_ok = ifcopenshell.api.run("pset.add_pset", model, product=wall_ok, name="Pset_WallCommon")
    ifcopenshell.api.run(
        "pset.edit_pset",
        model,
        pset=pset_ok,
        properties={"IsExternal": True, "FireRating": "A2-s1,d0", "ThermalTransmittance": 0.18},
    )
    qto_ok = ifcopenshell.api.run("pset.add_qto", model, product=wall_ok, name="Qto_WallBaseQuantities")
    ifcopenshell.api.run("pset.edit_qto", model, qto=qto_ok, properties={"GrossSideArea": 120.5})
    epd_ok = ifcopenshell.api.run("pset.add_pset", model, product=wall_ok, name="Pset_EnvironmentalImpactIndicators")
    ifcopenshell.api.run("pset.edit_pset", model, pset=epd_ok, properties={"GlobalWarmingPotential": 42.0})
    mat = ifcopenshell.api.run("material.add_material", model, name="MineralWool_Cladding")
    ifcopenshell.api.run("material.assign_material", model, products=[wall_ok], material=mat)

    # Incomplete exterior wall (missing FireRating, U-value, Material, EPD -> IDS must catch)
    wall_gap = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcWall", name="North_Wall_Gap")
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storeys[1], products=[wall_gap])
    pset_gap = ifcopenshell.api.run("pset.add_pset", model, product=wall_gap, name="Pset_WallCommon")
    ifcopenshell.api.run("pset.edit_pset", model, pset=pset_gap, properties={"IsExternal": True})
    qto_gap = ifcopenshell.api.run("pset.add_qto", model, product=wall_gap, name="Qto_WallBaseQuantities")
    ifcopenshell.api.run("pset.edit_qto", model, qto=qto_gap, properties={"GrossSideArea": 95.0})

    # Interior wall (must be excluded by exterior bay extractor)
    wall_int = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcWall", name="Core_Interior")
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storeys[0], products=[wall_int])
    pset_int = ifcopenshell.api.run("pset.add_pset", model, product=wall_int, name="Pset_WallCommon")
    ifcopenshell.api.run("pset.edit_pset", model, pset=pset_int, properties={"IsExternal": False})

    # Facade panel (IfcCurtainWall) with missing metadata
    cw = ifcopenshell.api.run("root.create_entity", model, ifc_class="IfcCurtainWall", name="West_Facade_Bay")
    ifcopenshell.api.run("spatial.assign_container", model, relating_structure=storeys[2], products=[cw])
    qto_cw = ifcopenshell.api.run("pset.add_qto", model, product=cw, name="Qto_CurtainWallBaseQuantities")
    ifcopenshell.api.run("pset.edit_qto", model, qto=qto_cw, properties={"GrossArea": 80.0})

    ifc_path = tmp_path / "synthetic_munich_gk5.ifc"
    model.write(str(ifc_path))
    return ifc_path


def test_skill1_ifc_facade_extract(synthetic_ifc_model: Path, tmp_path: Path) -> None:
    out_json = tmp_path / "bays.json"
    _run_script(
        "skills/ifc-facade-bay-extract/scripts/ifc_facade_extract.py",
        ["--ifc", str(synthetic_ifc_model), "--out", str(out_json)],
    )
    data = json.loads(out_json.read_text(encoding="utf-8"))
    assert data["schema"].startswith("IFC4X3")
    assert data["storey_count"] == 6
    assert data["building_height_m"] == 21.0
    assert data["bay_count"] == 3  # 2 exterior walls + 1 IfcCurtainWall; interior wall excluded
    assert data["total_exterior_area_m2"] == pytest.approx(295.5, rel=1e-3)


def test_skill2_eu_facade_ids_check(synthetic_ifc_model: Path, tmp_path: Path) -> None:
    out_json = tmp_path / "ids_report.json"
    _run_script(
        "skills/eu-facade-ids-check/scripts/run_ids_check.py",
        ["--ifc", str(synthetic_ifc_model), "--out", str(out_json)],
    )
    data = json.loads(out_json.read_text(encoding="utf-8"))
    assert data["ids_xsd_valid"] is True
    assert data["overall_status"] == "FAIL"
    assert data["total_failed_entity_checks"] == 3  # wall_gap fails 2 specs, cw fails 1 spec
    assert len(data["specifications"]) == 3


def test_skill3_de_code_checklist() -> None:
    res = _run_script(
        "skills/de-facade-code-checklist/scripts/de_code_checklist.py",
        ["--height-m", "21.5", "--gfa-m2", "3200", "--units", "6", "--state", "BY"],
    )
    data = json.loads(res.stdout)
    assert data["classification"]["gebaeudeklasse"] == "GK 5"
    assert data["classification"]["is_hochhaus"] is False
    assert any("Art. 44a BayBO" in item["basis"] for item in data["checklist"])

    res_hh = _run_script(
        "skills/de-facade-code-checklist/scripts/de_code_checklist.py",
        ["--height-m", "28.0", "--gfa-m2", "6000", "--units", "10", "--state", "BY"],
    )
    data_hh = json.loads(res_hh.stdout)
    assert data_hh["classification"]["is_hochhaus"] is True


def test_skill4_en1991_wind_pressure_screen() -> None:
    res = _run_script(
        "skills/en1991-wind-zone-lookup/scripts/wind_pressure_screen.py",
        ["--vb0", "22.5", "--ce-z", "2.1", "--cpe", "-1.4", "--gamma-q", "1.5"],
    )
    data = json.loads(res.stdout)
    # q_b = 0.5 * 1.25 * 22.5^2 / 1000 = 0.31640625 kN/m^2
    # q_p = 2.1 * 0.31640625 = 0.664453125 kN/m^2
    # w_e = -1.4 * 0.664453125 = -0.930234375 kN/m^2
    assert data["results"]["q_b_kn_m2"] == pytest.approx(0.3164, abs=1e-4)
    assert data["results"]["q_p_z_kn_m2"] == pytest.approx(0.6645, abs=1e-4)
    assert data["results"]["w_e_sls_kn_m2"] == pytest.approx(-0.9302, abs=1e-4)
    assert data["results"]["w_ed_uls_kn_m2"] == pytest.approx(-1.3954, abs=1e-4)
    assert data["results"]["action_direction"] == "suction"


def test_skill5_eu_reg_readiness() -> None:
    res = _run_script(
        "skills/eu-epbd-cpr-cbam-readiness/scripts/eu_reg_readiness.py",
        [
            "--building-type",
            "non_residential",
            "--useful-floor-area-m2",
            "2100",
            "--new-build",
            "--cn-codes",
            "7604,7308",
            "--non-eu-import",
        ],
    )
    data = json.loads(res.stdout)
    assert data["epbd_2024_1275"]["solar_deployment_triggered"] is True
    assert data["eu_cpr_2024_3110"]["status"] == "ACTION_REQUIRED"
    assert data["eu_cbam_2023_956"]["cbam_reporting_flag"] is True
    assert len(data["eu_cbam_2023_956"]["matched_cn_codes"]) == 2
    assert data["epd_en15804_presence"]["status"] == "MISSING"
    assert data["gap_count"] == 4


def test_skill6_bcf_export_and_xml_validity(tmp_path: Path) -> None:
    findings = [
        {
            "title": "Missing FireRating on North_Wall_Gap",
            "description": "Populate Pset_WallCommon.FireRating before LP 3 submission.",
            "priority": "High",
            "topic_type": "Metadata",
            "ifc_guid": "2O2Fr$t4X7Zf8NOew3FLOH",
            "labels": ["IDS", "Fire-Metadata"],
        },
        {
            "title": "Missing EPD Reference on Exterior Envelope",
            "description": "Attach EN 15804+A2 EPD identifier.",
            "priority": "Normal",
            "topic_type": "Sustainability",
            "labels": ["EPD", "CPR"],
        },
    ]
    in_json = tmp_path / "findings.json"
    out_bcf = tmp_path / "facade_review.bcf"
    in_json.write_text(json.dumps(findings), encoding="utf-8")

    res = _run_script(
        "skills/bcf-facade-issues/scripts/bcf_export.py",
        ["--in", str(in_json), "--out", str(out_bcf)],
    )
    summary = json.loads(res.stdout)
    assert summary["topic_count"] == 2
    assert out_bcf.is_file()

    with zipfile.ZipFile(out_bcf, "r") as zf:
        names = set(zf.namelist())
        assert "bcf.version" in names
        version_root = ET.fromstring(zf.read("bcf.version"))
        assert version_root.attrib["VersionId"] == "2.1"

        for guid in summary["topic_guids"]:
            assert f"{guid}/markup.bcf" in names
            assert f"{guid}/viewpoint.bcfv" in names
            markup_root = ET.fromstring(zf.read(f"{guid}/markup.bcf"))
            topic_el = markup_root.find("Topic")
            assert topic_el is not None
            assert topic_el.attrib["Guid"] == guid
            ET.fromstring(zf.read(f"{guid}/viewpoint.bcfv"))


def test_ip_firewall_scanner_zero_violations() -> None:
    res = _run_script("scripts/check_ip_firewall.py", [])
    data = json.loads(res.stdout)
    assert data["status"] == "PASS"
    assert data["violations"] == 0
