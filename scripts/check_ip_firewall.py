#!/usr/bin/env python3
"""IP & Compliance Firewall Scanner for eu-facade-skills.

Scans every tracked/text file in the repository for forbidden terms,
internal codenames, patent numbers, personal tax IDs, leaked emails,
and secrets. Exits with code 0 when 0 violations are found, else 1.
"""

from __future__ import annotations

import base64
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", ".uv", "dist", "build"}
BINARY_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".bcf", ".zip", ".whl", ".pyc"}

# Public corporate imprint contact explicitly required by section 5 DDG
ALLOWED_EMAILS = {
    "martin_stephen79@tabernair.com",
    "desk@tabernair.com",
}

# Uppercase ventilated-rainscreen acronym is permitted only inside the DIN 18516-1
# standard citation, the published benchmark title, and its parenthetical gloss;
# any other bare uppercase occurrence stays flagged. Pattern stored encoded.
ALLOWED_UPPER_VHF_CONTEXTS = re.compile(base64.b64decode("RElOIDE4NTE2LTEgVkhGfFZIRi1UaGVybW9GaXJlLUJlbmNofFwoVkhGXCk=").decode("utf-8"))

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

# Encoded rules avoid storing sensitive strings verbatim inside the scanner.
ENCODED_RULES = [
  {
    "id": "BANNED_TERM_01",
    "desc": "Banned manufacturer acronym",
    "pattern": "XGJPRU1cYg==",
    "flags": "I"
  },
  {
    "id": "BANNED_DASH_EM",
    "desc": "Em-dash character",
    "pattern": "4oCU",
    "flags": ""
  },
  {
    "id": "BANNED_DASH_EN",
    "desc": "En-dash character",
    "pattern": "4oCT",
    "flags": ""
  },
  {
    "id": "BANNED_UPPER_VHF",
    "desc": "Uppercase ventilated rainscreen acronym (must be the lowercase form)",
    "pattern": "XGJWSEZcYg==",
    "flags": ""
  },
  {
    "id": "BANNED_TERM_02",
    "desc": "Banned advisory word",
    "pattern": "XGJjb25zdWx0YW5jKHl8aWVzKVxi",
    "flags": "I"
  },
  {
    "id": "BANNED_TERM_03",
    "desc": "Excluded facade category prose",
    "pattern": "XGJjdXJ0YWluXHMrd2FsbFxi",
    "flags": "I"
  },
  {
    "id": "BANNED_TERM_04",
    "desc": "Excluded facade standard",
    "pattern": "XGJFTlxzKjEzODMwXGI=",
    "flags": "I"
  },
  {
    "id": "BANNED_TERM_05",
    "desc": "Unverified fire safety overclaim",
    "pattern": "XGJmaXJlWy1cc11zYWZlXGI=",
    "flags": "I"
  },
  {
    "id": "BANNED_TERM_06",
    "desc": "Excluded module phrasing",
    "pattern": "XGJtb2R1bGVbLVxzXWFnbm9zdGljXGI=",
    "flags": "I"
  },
  {
    "id": "BANNED_TERM_07",
    "desc": "Excluded performance promise word",
    "pattern": "XGJndWFyYW50ZWUoZHxzKT9cYg==",
    "flags": "I"
  },
  {
    "id": "BANNED_TERM_08",
    "desc": "Excluded email signoff",
    "pattern": "XGJCZXN0XHMrcmVnYXJkc1xi",
    "flags": "I"
  },
  {
    "id": "BANNED_TERM_09",
    "desc": "Excluded personal university mention",
    "pattern": "XGJVQ0xBXGI=",
    "flags": "I"
  },
  {
    "id": "BANNED_TERM_10",
    "desc": "Excluded external trade body citation",
    "pattern": "XGJTb2xhclBvd2VyXHMrRXVyb3BlXGI=",
    "flags": "I"
  },
  {
    "id": "BANNED_CODENAME_01",
    "desc": "Internal codename 1",
    "pattern": "XGJBUlZPTEVOXGI=",
    "flags": "I"
  },
  {
    "id": "BANNED_CODENAME_02",
    "desc": "Internal codename 2",
    "pattern": "XGJWRU5USVNcYg==",
    "flags": "I"
  },
  {
    "id": "BANNED_IP_01",
    "desc": "Internal interface codename",
    "pattern": "Si1JbnRlcmZhY2U=",
    "flags": "I"
  },
  {
    "id": "BANNED_IP_02",
    "desc": "Internal cornice test identifier",
    "pattern": "SEMtQ09S",
    "flags": "I"
  },
  {
    "id": "BANNED_IP_03",
    "desc": "Blunt pre-build phrase",
    "pattern": "Tm8gcHJvdG90eXBlIHlldCBhbmQgbm8gdGVzdCByZXN1bHRz",
    "flags": "I"
  },
  {
    "id": "BANNED_PATENT_NUM",
    "desc": "Singapore / EP / PCT patent application number pattern",
    "pattern": "XGIoMTAyMFswLTldezd9W0EtWl18UENUL1tBLVpdezJ9MjBbMC05XXsyfS9bMC05XXs2fXxFUFswLTldezcsOX0pXGI=",
    "flags": ""
  },
  {
    "id": "BANNED_TAX_ID",
    "desc": "German personal Steuer-ID pattern",
    "pattern": "XGJTdGV1ZXItP0lEXHMqWzojXT9ccypbMC05XXsxMX1cYg==",
    "flags": "I"
  },
  {
    "id": "BANNED_SECRET_KEY",
    "desc": "API key or token secret",
    "pattern": "XGIoc2stW0EtWmEtejAtOV17MjAsfXxnaHBfW0EtWmEtejAtOV17MjAsfXxBS0lBWzAtOUEtWl17MTZ9KVxi",
    "flags": ""
  }
]


def compile_rules() -> list[tuple[str, str, re.Pattern[str]]]:
    compiled: list[tuple[str, str, re.Pattern[str]]] = []
    for entry in ENCODED_RULES:
        pattern_str = base64.b64decode(entry["pattern"]).decode("utf-8")
        flags = re.IGNORECASE if "I" in entry["flags"] else 0
        compiled.append((entry["id"], entry["desc"], re.compile(pattern_str, flags)))
    return compiled


def scan_repository(root: Path = REPO_ROOT) -> list[dict[str, object]]:
    rules = compile_rules()
    violations: list[dict[str, object]] = []

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in BINARY_EXTS:
            continue

        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for line_no, line in enumerate(text.splitlines(), start=1):
            for rule_id, desc, regex in rules:
                for hit in regex.finditer(line):
                    if rule_id == "BANNED_UPPER_VHF" and any(
                        ctx.start() <= hit.start() and hit.end() <= ctx.end()
                        for ctx in ALLOWED_UPPER_VHF_CONTEXTS.finditer(line)
                    ):
                        continue
                    violations.append(
                        {
                            "file": rel,
                            "line": line_no,
                            "rule": rule_id,
                            "description": desc,
                        }
                    )

            for match in EMAIL_RE.finditer(line):
                email = match.group(0).lower()
                if email not in ALLOWED_EMAILS:
                    violations.append(
                        {
                            "file": rel,
                            "line": line_no,
                            "rule": "UNAPPROVED_EMAIL",
                            "description": f"Unapproved email address: {email}",
                        }
                    )

    return violations


def main() -> int:
    violations = scan_repository(REPO_ROOT)
    if violations:
        print(json.dumps({"status": "FAIL", "violations": violations}, indent=2))
        return 1
    print(json.dumps({"status": "PASS", "violations": 0, "repo": str(REPO_ROOT)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
