# CFP-101 Problem Set: The 100 cm²/m Fire-Barrier Trap

**Module:** CFP-101 (Undergraduate Final Year / MSc / Professional Engineering)  
**Author:** Dr Martin Stephen | Tabernair UG (haftungsbeschränkt), Erlangen, Germany | ORCID: [0009-0001-2059-9597](https://orcid.org/0009-0001-2059-9597)  
**Worked Solutions & Complete Analytical Derivations:** [Coupled Facade Physics, Issue #1 (Substack)](https://tabernair.substack.com/p/the-100-cmm-trap-why-europes-fire?utm_source=github&utm_medium=problemset01&utm_campaign=cfp_courses)  
**Open Verification Script:** [`verify_issue01_benchmark.py`](../../challenges/open-reproducibility-challenge-01/verify_issue01_benchmark.py)  
**Status:** Pre-test analytical and numerical modelling problem set for academic instruction.

---

## Learning Outcomes

Upon completing this problem set, students will be able to:
1. Compute the geometric flow-area contraction ratio imposed by horizontal facade fire barriers on a rear-ventilated `DIN 18516-1 VHF` air gap.
2. Formulate the coupled Boussinesq buoyancy-momentum balance linking chimney segment height, hydraulic friction, and local barrier minor-loss coefficients.
3. Evaluate rear advective heat rejection and steady-state PV cell temperature shift between unobstructed and barrier-choked ventilated air gaps.
4. Calculate first-order Arrhenius thermal-ageing acceleration factors and thermal-ageing life-margin loss for halide-perovskite vs crystalline-silicon BIPV modules.
5. Translate coupled thermal-degradation shifts into 30-year institutional balance-sheet and tender-diligence risk questions.

---

## Reference Boundary Conditions (Use Across All Problems Unless Noted)

- Rear-ventilated `DIN 18516-1 VHF` facade with air-gap depth `d_gap = 50 mm` (0.050 m)
- Two-storey inter-barrier chimney segment height `H_seg = 6.0 m`
- Statutory fire-barrier reference: German `MVV TB (Edition 2026/1, Annex 6 (Stand: April 2026), Section 4.1(1)-(9))` maximum free opening area `A_open = 100 cm²/m`
- Clear-sky summer peak: solar irradiance `G = 800 W/m²`, ambient air temperature `T_amb = 28.0 °C`, external wind speed `v_wind = 1.0 m/s`
- Boltzmann constant: `k_B = 8.617333262e-5 eV/K`
- PV power temperature coefficients: 2T monolithic perovskite-silicon tandem `-0.25%/K`; crystalline silicon `-0.35%/K` (referenced to `T_STC = 25.0 °C`)

---

## Problem 1: Statutory Flow-Area Contraction & Hydraulic Diameter (15 Points)

**(a)** Calculate the unobstructed cross-sectional ventilated air-gap area per linear metre of facade width for `d_gap = 50 mm` and `d_gap = 80 mm`.  
**(b)** Under the `100 cm²/m` horizontal fire-barrier cap, compute the dimensionless open-area ratio `open_ratio = A_open / (d_gap * 1 m)` and percentage flow-area contraction for both air-gap depths.  
**(c)** Explain physically why increasing the rear air-gap depth from 50 mm to 80 mm while retaining a fixed `100 cm²/m` static barrier makes the local contraction ratio more severe.

---

## Problem 2: Coupled Buoyancy-Momentum Equilibrium & Flow-Regime Collapse (20 Points)

The steady-state two-storey vertical momentum balance for a rear-ventilated facade segment is:

`rho_m * g * beta * (T_air,m - T_amb) * H_seg + dP_wind = 0.5 * rho_m * v_air^2 * [ f(Re_Dh) * (H_seg / D_h) + K_in + K_out + n_bar * K_barrier ]`

**(a)** Using the Boussinesq ideal-gas approximation (`rho_m = 353 / T_air,m[K]`, `beta = 1 / T_air,m[K]`), compute the stack buoyancy driving head (in Pa) for a mean air-gap temperature rise `(T_air,m - T_amb) = 10.0 K` over `H_seg = 6.0 m`.  
**(b)** In the Issue #1 pre-test benchmark, bulk upward air velocity drops from `0.926 m/s` (open baseline, `K_bar = 0.00`) to `0.295 m/s` (sharp-edged 100 cm²/m steel slot, `K_bar = 48.72`). Compute the percentage drop in bulk velocity and show how the Reynolds number based on hydraulic diameter `D_h = 2 * d_gap = 0.10 m` transitions from turbulent (`Re_Dh = 5,585`) into a laminarised regime (`Re_Dh = 1,740`).  
**(c)** Compare the steel slot (`K_bar = 48.72`, `v_air = 0.295 m/s`) against a 150 mm high mineral-wool horizontal barrier (`K_bar = 35.01`, `v_air = 0.331 m/s`). Why does reducing `K_bar` by 28% recover only `0.036 m/s` of velocity?

---

## Problem 3: Buoyancy Cooling Penalty & Instantaneous PV Efficiency Trap (20 Points)

From the coupled four-node energy balance at nominal summer peak:
- Open 50 mm ventilated air gap: `T_cell = 54.07 °C`, `q_adv = 125.2 W/m²`
- MVV TB 100 cm²/m steel slot: `T_cell = 59.01 °C`, `q_adv = 57.2 W/m²`
- Fully stagnant closed air gap: `T_cell = 63.07 °C`, `q_adv = 0.0 W/m²`

**(a)** Compute the cell heating penalty `dT_cell` caused by the 100 cm²/m barrier, the percentage drop in rear advective heat rejection, and the exact percentage of open-gap buoyancy cooling forfeited.  
**(b)** Calculate the instantaneous relative electrical efficiency drop caused by the `+4.94 K` temperature rise for:
1. A 2T monolithic perovskite-silicon tandem (`-0.25%/K`), and
2. A conventional crystalline-silicon BIPV module (`-0.35%/K`).  
**(c)** Explain why a facade yield engineer looking only at the instantaneous efficiency dip could mistakenly conclude that 2T perovskite-silicon tandems are insensitive to fire-barrier choking.

---

## Problem 4: Halide-Perovskite Arrhenius Thermal-Ageing Kinetics (25 Points)

Thermally activated degradation obeys the first-order Arrhenius acceleration factor:

`AF_T = exp[ (E_a / k_B) * (1 / T_cell,open - 1 / T_cell,barrier) ]`

where temperatures are expressed in Kelvin (`T[K] = T[°C] + 273.15`).

**(a)** Compute `AF_T` and the consumed thermal-ageing life margin `(1 - 1 / AF_T) * 100%` for the nominal `54.07 °C -> 59.01 °C` shift at four activation energies: `E_a = 0.60 eV`, `0.65 eV`, `0.70 eV`, and `0.85 eV`.  
**(b)** Repeat the calculation at `E_a = 0.70 eV` for the 95th-percentile urban street-canyon heating penalty (`dT_cell = +6.93 K`, `T_cell,barrier = 61.00 °C`).  
**(c)** Verify all computed figures programmatically by running `python3 challenges/open-reproducibility-challenge-01/verify_issue01_benchmark.py`.

---

## Problem 5: Global Sensitivity & 30-Year Balance-Sheet Underwriting (20 Points)

The Issue #1 9,216-evaluation Saltelli-Sobol sensitivity audit reports:
- External wind speed first-order index: `S_1(v_wind) = 0.595`
- Solar irradiance first-order index: `S_1(G) = 0.290`
- Static barrier edge-geometry loss multiplier total-order index: `S_T(K_mult) = 0.002`

**(a)** Interpret `S_1(v_wind) = 0.595` and `S_T(K_mult) = 0.002` for a facade contractor proposing to chamfer a static `100 cm²/m` steel slot to "solve" rear-gap overheating.  
**(b)** Draft three concrete, VOB/A-neutral technical diligence questions that an institutional lender or building owner should require before signing a 30-year BIPV facade warranty on a high-rise European commercial building.

---

## Grading Rubric Summary (100 Points Total)

| Section | Weight | Mastery Criteria |
| :--- | :---: | :--- |
| Problem 1 (Contraction Geometry) | 15% | Exact open ratios (0.200 and 0.125) and clear physical reasoning |
| Problem 2 (Buoyancy & Hydraulics) | 20% | Exact Boussinesq head, Re_Dh regime identification, nonlinear drag insight |
| Problem 3 (Cooling & Efficiency) | 20% | Exact 54.9% cooling forfeiture, -1.33% (2T tandem) vs -1.92% fixed-dT (-2.24% coupled) c-Si |
| Problem 4 (Arrhenius Kinetics) | 25% | Exact AF_T across 0.60 to 0.85 eV, Kelvin conversion, script verification |
| Problem 5 (Sensitivity & Underwriting) | 20% | Correct Sobol interpretation and bankable, code-accurate tender questions |

---

*Full step-by-step worked derivations, Python solution notebooks, and educator answer keys are available to subscribers of [Coupled Facade Physics on Substack](https://tabernair.substack.com/p/the-100-cmm-trap-why-europes-fire?utm_source=github&utm_medium=problemset01&utm_campaign=cfp_courses). Verified students and PhD researchers may request academic access by emailing **desk@tabernair.com** from a university email address.*
