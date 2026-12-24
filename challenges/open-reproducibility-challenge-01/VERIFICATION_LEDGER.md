# Open Reproducibility Challenge #01: Public Verification Ledger

**Maintained by:** Tabernair UG (haftungsbeschränkt), Erlangen, Germany  
**Benchmark Reference:** *Coupled Facade Physics* Issue #1 (`verify_issue01_benchmark.py`)  
**Objective:** Build a transparent, neutral, pre-competitive evidence ledger toward a unified European (CEN) and global (ISO) coupled fire-and-thermal facade testing framework.

All entries below are logged publicly regardless of whether they confirm, refine, or challenge the baseline analytical and numerical model. All Tabernair baseline figures remain purely pre-test analytical and numerical modelling results; no physical facade specimen build or measured laboratory test data is claimed.

---

## Verification Ledger

| ID | Date (CET) | Organisation / Laboratory | Country | Method / Solver | Reported dT_cell (K) | Reported AF_T (E_a = 0.70 eV) | Status | Notes / Reference |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `V-000` | 2026-12-24 | Tabernair UG (haftungsbeschränkt) | Germany | 1D coupled buoyancy-momentum + 4-node radiative-convective + 9,216-run Saltelli-Sobol | `+4.94 K` (P95 `+6.93 K`) | `1.45x` (P95 `1.70x`) | Baseline Published | Pre-test reference model (`verify_issue01_benchmark.py`) |
| `V-001` | Open | Fraunhofer ISE / IBP | Germany | Invited (independent 1D / CFD / rig protocol) | Pending | Pending | Open Invitation | 90-day challenge window active |
| `V-002` | Open | CSEM / ETH Zurich | Switzerland | Invited (independent BIPV thermal-ageing review) | Pending | Pending | Open Invitation | 90-day challenge window active |
| `V-003` | Open | CSTB | France | Invited (IT 249 / LEPIR II vs coupled cooling review) | Pending | Pending | Open Invitation | 90-day challenge window active |
| `V-004` | Open | TU Delft | Netherlands | Invited (facade heat-transfer / CFD replication) | Pending | Pending | Open Invitation | 90-day challenge window active |
| `V-005` | Open | MIT / NREL | United States | Invited (perovskite Arrhenius & NFPA 285 comparison) | Pending | Pending | Open Invitation | 90-day challenge window active |
| `V-006` | Open | SERIS | Singapore | Invited (tropical vertical BIPV thermal-stress review) | Pending | Pending | Open Invitation | 90-day challenge window active |
| `V-007` | Open | CEN / ISO / National Code Committees | EU / Global | Invited (unified fire-and-thermal test standard input) | Pending | Pending | Open Invitation | Pre-competitive harmonisation track |

---

## How to Add Your Entry

Submit a Pull Request updating this table, open a GitHub Issue tagged `reproducibility-challenge-01`, or email **desk@tabernair.com** with:

1. Organisation and lead reviewer name (or anonymous peer-review label if preferred).
2. Method or solver used (analytical, network model, conjugate heat-transfer CFD, or physical rig protocol).
3. Boundary conditions and any deviations from the nominal Issue #1 case (`G = 800 W/m²`, `T_amb = 28 °C`, `v_wind = 1.0 m/s`, `d_gap = 50 mm`, `H_seg = 6.0 m`).
4. Numeric outputs (`v_air`, `T_cell`, `dT_cell`, `AF_T`) and public repository or preprint link.

---

*Licence & IP Notice: Ledger documentation is MIT-licensed (NO PATENT LICENSE GRANTED). Pending patent applications for Tabernair's ventilated DIN 18516-1 VHF BIPV facade system are personally owned by Dr Martin Stephen and exclusively licensed to Tabernair UG (haftungsbeschränkt).*
