#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Deterministic Eurocode wind velocity pressure equation calculator (user-supplied parameters).

Implements standard physical equations:
  v_b = c_dir * c_season * v_b0
  q_b = 0.5 * rho * v_b^2 / 1000  [kN/m^2]
  q_p(z) = c_e(z) * q_b           [kN/m^2]
  w_e = q_p(z) * c_pe             [kN/m^2]
  w_ed = gamma_q * w_e            [kN/m^2]

Zero DIN Media tables are embedded (section 2 / section 5 Abs. 3 UrhG).
Informational screening only; not a Standsicherheitsnachweis (Art. 61 BayBO).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

NOTICE = (
    "Informational physical-equation screening under MIT License (AS IS, no warranty). "
    "Not a Standsicherheitsnachweis or structural proof (Art. 61 BayBO; section 145 BGB). "
    "All standard parameters are user-supplied from licensed copies of DIN EN 1991-1-4/NA."
)


def compute_wind_pressure(
    vb0_m_s: float,
    ce_z: float,
    cpe: float,
    c_dir: float = 1.0,
    c_season: float = 1.0,
    rho_kg_m3: float = 1.25,
    gamma_q: float = 1.5,
) -> dict[str, Any]:
    if vb0_m_s <= 0:
        raise ValueError("vb0_m_s must be positive.")
    if ce_z <= 0:
        raise ValueError("ce_z must be positive.")
    if rho_kg_m3 <= 0:
        raise ValueError("rho_kg_m3 must be positive.")
    if c_dir <= 0 or c_season <= 0 or gamma_q <= 0:
        raise ValueError("c_dir, c_season, and gamma_q must be positive.")

    v_b = c_dir * c_season * vb0_m_s
    q_b_kn_m2 = 0.5 * rho_kg_m3 * (v_b ** 2) / 1000.0
    q_p_kn_m2 = ce_z * q_b_kn_m2
    w_e_kn_m2 = q_p_kn_m2 * cpe
    w_ed_kn_m2 = gamma_q * w_e_kn_m2

    return {
        "notice": NOTICE,
        "inputs": {
            "vb0_m_s": vb0_m_s,
            "c_dir": c_dir,
            "c_season": c_season,
            "rho_kg_m3": rho_kg_m3,
            "ce_z": ce_z,
            "cpe": cpe,
            "gamma_q": gamma_q,
        },
        "results": {
            "v_b_m_s": round(v_b, 4),
            "q_b_kn_m2": round(q_b_kn_m2, 4),
            "q_p_z_kn_m2": round(q_p_kn_m2, 4),
            "w_e_sls_kn_m2": round(w_e_kn_m2, 4),
            "w_ed_uls_kn_m2": round(w_ed_kn_m2, 4),
            "action_direction": "suction" if w_e_kn_m2 < 0 else "pressure",
        },
        "clause_pointers": [
            "DIN EN 1991-1-4 Clause 4.2 (Basic values: v_b = c_dir * c_season * v_b0)",
            "DIN EN 1991-1-4 Clause 4.5 (Peak velocity pressure: q_p(z) = c_e(z) * q_b)",
            "DIN EN 1991-1-4 Clause 5.2 (External wind pressure: w_e = q_p(z) * c_pe)",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Eurocode wind velocity pressure equation calculator.")
    parser.add_argument("--input-json", help="Optional JSON file containing input parameters")
    parser.add_argument("--vb0", type=float, help="User-supplied basic wind velocity v_b,0 (m/s)")
    parser.add_argument("--ce-z", type=float, help="User-supplied exposure factor c_e(z)")
    parser.add_argument("--cpe", type=float, help="User-supplied external pressure coefficient c_pe (negative=suction)")
    parser.add_argument("--c-dir", type=float, default=1.0, help="Directional factor c_dir (default 1.0)")
    parser.add_argument("--c-season", type=float, default=1.0, help="Seasonal factor c_season (default 1.0)")
    parser.add_argument("--rho", type=float, default=1.25, help="Air density rho in kg/m^3 (default 1.25)")
    parser.add_argument("--gamma-q", type=float, default=1.5, help="ULS variable load factor gamma_Q (default 1.5)")
    parser.add_argument("--out", help="Optional path to output JSON file")
    args = parser.parse_args()

    if args.input_json:
        data = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
        result = compute_wind_pressure(
            vb0_m_s=float(data["vb0_m_s"]),
            ce_z=float(data["ce_z"]),
            cpe=float(data["cpe"]),
            c_dir=float(data.get("c_dir", 1.0)),
            c_season=float(data.get("c_season", 1.0)),
            rho_kg_m3=float(data.get("rho_kg_m3", 1.25)),
            gamma_q=float(data.get("gamma_q", 1.5)),
        )
    else:
        if args.vb0 is None or args.ce_z is None or args.cpe is None:
            parser.error("Provide --input-json OR all of --vb0, --ce-z, and --cpe.")
        result = compute_wind_pressure(
            vb0_m_s=args.vb0,
            ce_z=args.ce_z,
            cpe=args.cpe,
            c_dir=args.c_dir,
            c_season=args.c_season,
            rho_kg_m3=args.rho,
            gamma_q=args.gamma_q,
        )

    payload = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
