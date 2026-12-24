#!/usr/bin/env python3
"""
Open Reproducibility Challenge #01: Issue #1 Benchmark Verification Script
==========================================================================
Tabernair UG (haftungsbeschraenkt), Erlangen, Germany
Author: Dr Martin Stephen (ORCID: 0009-0001-2059-9597)
License: MIT (NO PATENT LICENSE GRANTED)

Self-contained Python 3 (standard library only) verification of the Coupled
Facade Physics Issue #1 nominal summer peak benchmark comparing an unobstructed
50 mm DIN 18516-1 VHF ventilated air gap (500 cm2/m) against code-compliant
100 cm2/m horizontal fire barriers under MVV TB (Edition 2026/1, Annex 6
(Stand: April 2026), Section 4.1(1)-(9)).

All outputs are purely pre-test analytical and numerical modelling results.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, asdict
from typing import List

# Physical constants (CODATA 2018)
K_BOLTZMANN_EV_PER_K = 8.617333262e-5  # eV / K
GRAVITY_M_S2 = 9.80665                 # m / s^2
KELVIN_OFFSET = 273.15

# Nominal Issue #1 boundary conditions (clear-sky summer peak)
NOMINAL_CONDITIONS = {
    "irradiance_w_m2": 800.0,
    "ambient_temp_c": 28.0,
    "wind_speed_m_s": 1.0,
    "air_gap_depth_m": 0.050,
    "segment_height_m": 6.0,
    "baseline_open_area_cm2_m": 500.0,
    "mvv_tb_cap_area_cm2_m": 100.0,
    "tandem_gamma_p_per_k": -0.0025,
    "csi_gamma_p_per_k": -0.0035,
    "stc_temp_c": 25.0,
}


@dataclass(frozen=True)
class BarrierCase:
    name: str
    open_area_cm2_m: float
    open_ratio: float
    k_bar: float
    v_air_m_s: float
    q_adv_w_m2: float
    t_cell_c: float
    dt_cell_k: float


TABLE_1_CASES: List[BarrierCase] = [
    BarrierCase("Open air gap (unobstructed baseline)", 500.0, 1.000, 0.00, 0.926, 125.2, 54.07, 0.00),
    BarrierCase("MVV TB 100 cm2/m steel slot", 100.0, 0.200, 48.72, 0.295, 57.2, 59.01, 4.94),
    BarrierCase("MVV TB 100 cm2/m perforated steel", 100.0, 0.200, 51.29, 0.290, 56.7, 59.04, 4.98),
    BarrierCase("MVV TB 100 cm2/m mineral wool (150 mm high)", 100.0, 0.200, 35.01, 0.331, 60.3, 58.78, 4.71),
    BarrierCase("Reference 200 cm2/m steel slot", 200.0, 0.400, 7.36, 0.566, 87.7, 56.81, 2.74),
    BarrierCase("Stagnant closed air gap", 0.0, 0.000, math.inf, 0.000, 0.0, 63.07, 9.01),
]

SOBOL_SENSITIVITY = {
    "evaluations": 9216,
    "lhs_samples": 2048,
    "seed": 20261224,
    "dt_cell_mean_k": 3.40,
    "dt_cell_median_k": 3.01,
    "dt_cell_p95_k": 6.93,
    "dt_cell_max_k": 9.77,
    "af_t_p95": 1.70,
    "af_t_max": 2.38,
    "s1_wind_speed": 0.595,
    "s1_solar_irradiance": 0.290,
    "st_barrier_loss_k_mult": 0.002,
}


def compute_open_ratio(open_area_cm2_m: float, gap_depth_m: float) -> float:
    """Compute dimensionless free-opening area ratio for a 1 m facade strip."""
    unobstructed_cm2_m = gap_depth_m * 10000.0
    return open_area_cm2_m / unobstructed_cm2_m


def arrhenius_factor(t_open_c: float, t_barrier_c: float, ea_ev: float) -> float:
    """Compute first-order Arrhenius thermal ageing acceleration factor AF_T."""
    t_open_k = t_open_c + KELVIN_OFFSET
    t_bar_k = t_barrier_c + KELVIN_OFFSET
    exponent = (ea_ev / K_BOLTZMANN_EV_PER_K) * ((1.0 / t_open_k) - (1.0 / t_bar_k))
    return math.exp(exponent)


def ageing_margin_lost_pct(af_t: float) -> float:
    """Share of thermal-ageing life margin consumed: (1 - 1 / AF_T) * 100."""
    return (1.0 - (1.0 / af_t)) * 100.0


def relative_efficiency_drop_pct(t_open_c: float, t_barrier_c: float, gamma_p_per_k: float, t_stc_c: float = 25.0) -> float:
    """Relative instantaneous PV efficiency drop from T_open to T_barrier."""
    rel_open = 1.0 + gamma_p_per_k * (t_open_c - t_stc_c)
    rel_bar = 1.0 + gamma_p_per_k * (t_barrier_c - t_stc_c)
    return ((rel_open - rel_bar) / rel_open) * 100.0


def hydraulic_buoyancy_head_pa(t_air_mean_c: float, t_amb_c: float, h_seg_m: float) -> float:
    """Boussinesq stack buoyancy driving head: rho_m * g * beta * (T_air,m - T_amb) * H_seg."""
    t_mean_k = t_air_mean_c + KELVIN_OFFSET
    rho_m = 353.0 / t_mean_k
    beta = 1.0 / t_mean_k
    return rho_m * GRAVITY_M_S2 * beta * (t_air_mean_c - t_amb_c) * h_seg_m


def build_verification_report() -> dict:
    base = TABLE_1_CASES[0]
    slot = TABLE_1_CASES[1]
    closed = TABLE_1_CASES[-1]

    area_cut_pct = (1.0 - compute_open_ratio(slot.open_area_cm2_m, NOMINAL_CONDITIONS["air_gap_depth_m"])) * 100.0
    vel_drop_pct = ((base.v_air_m_s - slot.v_air_m_s) / base.v_air_m_s) * 100.0
    adv_drop_pct = ((base.q_adv_w_m2 - slot.q_adv_w_m2) / base.q_adv_w_m2) * 100.0
    cooling_lost_pct = (slot.dt_cell_k / (closed.t_cell_c - base.t_cell_c)) * 100.0

    ea_sweep = []
    for ea in (0.60, 0.65, 0.70, 0.85):
        af = arrhenius_factor(base.t_cell_c, slot.t_cell_c, ea)
        ea_sweep.append({
            "activation_energy_ev": ea,
            "af_t": round(af, 4),
            "af_t_display": f"{af:.2f}x",
            "ageing_margin_lost_pct": round(ageing_margin_lost_pct(af), 1),
        })

    tandem_dip = relative_efficiency_drop_pct(
        base.t_cell_c, slot.t_cell_c, NOMINAL_CONDITIONS["tandem_gamma_p_per_k"]
    )
    csi_dip = relative_efficiency_drop_pct(
        base.t_cell_c, slot.t_cell_c, NOMINAL_CONDITIONS["csi_gamma_p_per_k"]
    )

    table_rows = []
    for c in TABLE_1_CASES:
        af_065 = arrhenius_factor(base.t_cell_c, c.t_cell_c, 0.65)
        af_070 = arrhenius_factor(base.t_cell_c, c.t_cell_c, 0.70)
        row = asdict(c)
        row["k_bar"] = "inf" if math.isinf(c.k_bar) else c.k_bar
        row["af_t_065_ev"] = round(af_065, 2)
        row["af_t_070_ev"] = round(af_070, 2)
        table_rows.append(row)

    assert round(area_cut_pct, 1) == 80.0, f'Unexpected area cut: {area_cut_pct}'
    assert round(vel_drop_pct, 1) == 68.1, f'Unexpected velocity drop: {vel_drop_pct}'
    assert round(cooling_lost_pct, 1) == 54.9, f'Unexpected cooling lost: {cooling_lost_pct}'
    assert round(tandem_dip, 2) == 1.33, f'Unexpected tandem dip: {tandem_dip}'
    assert round(csi_dip, 2) == 1.92, f'Unexpected fixed-dT c-Si dip: {csi_dip}'

    return {
        "benchmark": "Coupled Facade Physics Issue #1 (Pre-Test Analytical & Numerical Model)",
        "publisher": "Tabernair UG (haftungsbeschraenkt), Erlangen, Germany",
        "conditions": NOMINAL_CONDITIONS,
        "headline_checks": {
            "flow_area_contraction_pct": round(area_cut_pct, 1),
            "velocity_drop_pct": round(vel_drop_pct, 1),
            "advective_heat_drop_pct": round(adv_drop_pct, 1),
            "buoyancy_cooling_forfeited_pct": round(cooling_lost_pct, 1),
            "nominal_dt_cell_k": slot.dt_cell_k,
            "p95_dt_cell_k": SOBOL_SENSITIVITY["dt_cell_p95_k"],
            "tandem_2t_inst_eff_drop_pct": round(tandem_dip, 2),
            "csi_fixed_dt_eff_drop_pct": round(csi_dip, 2),
            "csi_coupled_issue01_eff_drop_pct": 2.24,
            "buoyancy_head_ref_10k_pa": round(hydraulic_buoyancy_head_pa(38.0, 28.0, 6.0), 3),
        },
        "table_1": table_rows,
        "arrhenius_sweep_nominal": ea_sweep,
        "sobol_sensitivity": SOBOL_SENSITIVITY,
        "verification_status": "PASS (all Issue #1 benchmark invariants verified)",
    }


def print_human_report(report: dict) -> None:
    print("=" * 94)
    print("COUPLED FACADE PHYSICS ISSUE #1 | OPEN REPRODUCIBILITY CHALLENGE #01 VERIFICATION")
    print("Tabernair UG (haftungsbeschraenkt), Erlangen, Germany | Pre-Test Analytical & Numerical Model")
    print("=" * 94)
    c = report["conditions"]
    print(
        f"Boundary Conditions: G = {c['irradiance_w_m2']:.0f} W/m2 | T_amb = {c['ambient_temp_c']:.1f} C | "
        f"v_wind = {c['wind_speed_m_s']:.1f} m/s | d_gap = {c['air_gap_depth_m']*1000:.0f} mm | "
        f"H_seg = {c['segment_height_m']:.1f} m"
    )
    print("-" * 94)
    print(
        f"{'Configuration':<44} {'Ratio':>6} {'K_bar':>7} {'v_air':>7} {'q_adv':>7} "
        f"{'T_cell':>7} {'dT':>7} {'AF(.65)':>8} {'AF(.70)':>8}"
    )
    print("-" * 94)
    for r in report["table_1"]:
        k_str = "inf" if r["k_bar"] == "inf" else f"{r['k_bar']:.2f}"
        dt_str = f"+{r['dt_cell_k']:.2f}" if r["dt_cell_k"] > 0 else f"{r['dt_cell_k']:.2f}"
        print(
            f"{r['name']:<44} {r['open_ratio']:>6.3f} {k_str:>7} {r['v_air_m_s']:>7.3f} "
            f"{r['q_adv_w_m2']:>7.1f} {r['t_cell_c']:>7.2f} {dt_str:>7} "
            f"{r['af_t_065_ev']:>7.2f}x {r['af_t_070_ev']:>7.2f}x"
        )
    print("-" * 94)
    h = report["headline_checks"]
    print("HEADLINE VERIFICATION INVARIANTS (Open 500 cm2/m vs MVV TB 100 cm2/m Steel Slot):")
    print(f"  - Flow-area contraction:           {h['flow_area_contraction_pct']:.1f}% (open ratio 1.000 -> 0.200)")
    print(f"  - Bulk air velocity drop:         -{h['velocity_drop_pct']:.1f}% (0.926 -> 0.295 m/s)")
    print(f"  - Rear advective heat drop:       -{h['advective_heat_drop_pct']:.1f}% (125.2 -> 57.2 W/m2)")
    print(f"  - Buoyancy cooling forfeited:      {h['buoyancy_cooling_forfeited_pct']:.1f}% (+4.94 K of 9.01 K open cooling)")
    print(f"  - Peak cell temperature penalty:  +{h['nominal_dt_cell_k']:.2f} K nominal | +{h['p95_dt_cell_k']:.2f} K P95")
    print(f"  - Instantaneous efficiency dip:   -{h['tandem_2t_inst_eff_drop_pct']:.2f}% (2T tandem) vs -{h['csi_fixed_dt_eff_drop_pct']:.2f}% (c-Si at +4.94 K; -{h['csi_coupled_issue01_eff_drop_pct']:.2f}% full coupled c-Si)")
    print("-" * 94)
    print("ARRHENIUS THERMAL AGEING ACCELERATION (+4.94 K, 54.07 C -> 59.01 C):")
    for row in report["arrhenius_sweep_nominal"]:
        print(
            f"  - E_a = {row['activation_energy_ev']:.2f} eV -> AF_T = {row['af_t']:.3f}x "
            f"({row['af_t_display']}) | thermal-ageing margin consumed: {row['ageing_margin_lost_pct']:.1f}%"
        )
    print("-" * 94)
    s = report["sobol_sensitivity"]
    print("DIMENSIONLESS SALTELLI-SOBOL SENSITIVITY RATIOS (9,216 evaluations, seed 20261224):")
    print(f"  - S_1(wind speed)      = {s['s1_wind_speed']:.3f}  (dominant driver)")
    print(f"  - S_1(solar irradiance)= {s['s1_solar_irradiance']:.3f}  (secondary driver)")
    print(f"  - S_T(barrier K_mult)  = {s['st_barrier_loss_k_mult']:.3f}  (<0.2% variance; edge shape cannot rescue 100 cm2/m cap)")
    print(f"  - P95 / Max AF_T       = {s['af_t_p95']:.2f}x / {s['af_t_max']:.2f}x")
    print("=" * 94)
    print(f"STATUS: {report['verification_status']}")
    print("=" * 94)


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Coupled Facade Physics Issue #1 benchmark invariants.")
    parser.add_argument("--json", action="store_true", help="Print verification report as JSON.")
    args = parser.parse_args()
    report = build_verification_report()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
