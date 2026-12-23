#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Clean-room, zero-dependency buildingSMART BCF 2.1 (.bcf) archive exporter.

Converts a JSON list of facade screening findings into a standard .bcf ZIP container
readable by Revit, ArchiCAD, and Solibri. Uses Python stdlib only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

NOTICE = (
    "Informational buildingSMART BCF 2.1 export under MIT License (AS IS, no warranty). "
    "Not a Pruefzeugnis or design sign-off (Art. 61 BayBO; section 145 BGB)."
)


def _xml_bytes(root: ET.Element) -> bytes:
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def build_bcf_version_xml() -> bytes:
    root = ET.Element("Version", attrib={"VersionId": "2.1"})
    detailed = ET.SubElement(root, "DetailedVersion")
    detailed.text = "2.1"
    return _xml_bytes(root)


def build_markup_xml(
    topic_guid: str,
    viewpoint_guid: str,
    finding: dict[str, Any],
    author: str,
    timestamp_iso: str,
) -> bytes:
    markup = ET.Element("Markup")

    ifc_guid = str(finding.get("ifc_guid") or "").strip()
    if ifc_guid:
        header = ET.SubElement(markup, "Header")
        file_el = ET.SubElement(header, "File", attrib={"IfcProject": str(finding.get("ifc_project_guid") or "")})
        fn = ET.SubElement(file_el, "Filename")
        fn.text = str(finding.get("ifc_filename") or "model.ifc")

    topic = ET.SubElement(
        markup,
        "Topic",
        attrib={
            "Guid": topic_guid,
            "TopicType": str(finding.get("topic_type") or "Issue"),
            "TopicStatus": str(finding.get("status") or "Open"),
        },
    )
    ET.SubElement(topic, "Title").text = str(finding.get("title") or "Untitled Facade Finding")
    ET.SubElement(topic, "Priority").text = str(finding.get("priority") or "Normal")
    ET.SubElement(topic, "CreationDate").text = timestamp_iso
    ET.SubElement(topic, "CreationAuthor").text = author
    ET.SubElement(topic, "Description").text = str(finding.get("description") or "")

    labels = finding.get("labels") or []
    if isinstance(labels, list):
        for label in labels:
            if str(label).strip():
                ET.SubElement(topic, "Labels").text = str(label).strip()

    vp = ET.SubElement(markup, "Viewpoints", attrib={"Guid": viewpoint_guid})
    ET.SubElement(vp, "Viewpoint").text = "viewpoint.bcfv"

    return _xml_bytes(markup)


def build_viewpoint_xml(viewpoint_guid: str, ifc_guid: str) -> bytes:
    vis = ET.Element("VisualizationInfo", attrib={"Guid": viewpoint_guid})
    if ifc_guid:
        components = ET.SubElement(vis, "Components")
        selection = ET.SubElement(components, "Selection")
        ET.SubElement(selection, "Component", attrib={"IfcGuid": ifc_guid})
    return _xml_bytes(vis)


def export_bcf(
    findings: list[dict[str, Any]],
    out_path: str | Path,
    author: str = "eu-facade-skills",
) -> dict[str, Any]:
    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    now_iso = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    topic_guids: list[str] = []
    with zipfile.ZipFile(out_file, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("bcf.version", build_bcf_version_xml())
        for finding in findings:
            t_guid = str(finding.get("guid") or uuid.uuid4())
            v_guid = str(uuid.uuid4())
            ifc_guid = str(finding.get("ifc_guid") or "").strip()

            zf.writestr(
                f"{t_guid}/markup.bcf",
                build_markup_xml(t_guid, v_guid, finding, author, now_iso),
            )
            zf.writestr(
                f"{t_guid}/viewpoint.bcfv",
                build_viewpoint_xml(v_guid, ifc_guid),
            )
            topic_guids.append(t_guid)

    return {
        "notice": NOTICE,
        "output_bcf": str(out_file),
        "bcf_version": "2.1",
        "topic_count": len(topic_guids),
        "topic_guids": topic_guids,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Export JSON facade findings to a BCF 2.1 (.bcf) archive.")
    parser.add_argument("--in", dest="in_path", required=True, help="Input JSON file (list of finding objects)")
    parser.add_argument("--out", required=True, help="Output .bcf archive path")
    parser.add_argument("--author", default="eu-facade-skills", help="BCF CreationAuthor label")
    args = parser.parse_args()

    raw = json.loads(Path(args.in_path).read_text(encoding="utf-8"))
    findings = raw if isinstance(raw, list) else raw.get("findings", [])
    summary = export_bcf(findings, args.out, author=args.author)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
