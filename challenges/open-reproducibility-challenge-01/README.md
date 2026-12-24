# Open Reproducibility Challenge #01: The 100 cm²/m Fire-Barrier Thermal-Choking Benchmark

**Convened by:** Dr Martin Stephen | Tabernair UG (haftungsbeschränkt), Erlangen, Germany | ORCID: [0009-0001-2059-9597](https://orcid.org/0009-0001-2059-9597)  
**Challenge Window:** 90 Days (24 December 2026 to 24 March 2027)  
**Canonical Technical Monograph:** [Coupled Facade Physics, Issue #1 (Substack)](https://tabernair.substack.com/p/the-100-cmm-trap-why-europes-fire?utm_source=github&utm_medium=challenge01&utm_campaign=cfp_issue_01)  
**Methodological Status:** Purely pre-test analytical and numerical modelling. No physical facade specimen has been built or tested yet, and no laboratory test results or regulatory approvals are claimed.

---

## 1. Purpose: A Neutral Technical Baseline for Unified European and Global Fire-and-Thermal Facade Testing

Across Europe and major global building markets, facade fire-safety regulations and photovoltaic thermal-yield standards operate in separate silos. National rules such as Germany's `MVV TB (Edition 2026/1, Annex 6 (Stand: April 2026), Section 4.1(1)-(9))`, France's `IT 249` / `LEPIR II`, the UK's `BS 8414` / `Approved Document B`, Switzerland's `VKF`, Spain's `CTE DB-SI`, and the United States' `NFPA 285` impose conflicting horizontal fire-barrier and airflow-restriction regimes on the exact same rear-ventilated `DIN 18516-1 VHF` solar facade.

Yet no harmonised European (CEN) or international (ISO) standard currently evaluates **coupled fire-barrier containment and long-term rear-gap buoyancy cooling** in a single reproducible framework.

This 90-day Open Reproducibility Challenge publishes the clean-room, open-source numerical benchmark behind *Coupled Facade Physics* Issue #1 so that national laboratories, research institutes, universities, and building-code committees can independently reproduce, stress-test, or challenge the 100 cm²/m thermal-choking result on neutral, pre-competitive ground.

---

## 2. Invited Laboratories, Research Groups, and Code Committees

We warmly invite independent replication, alternative solver comparisons (1D network models, conjugate heat-transfer CFD, or accredited full-scale rig protocols), and peer-reviewed critiques from:

- **Fraunhofer ISE** and **Fraunhofer IBP** (Germany)
- **CSEM** and **ETH Zurich** (Switzerland)
- **CSTB** (France)
- **TU Delft** (Netherlands)
- **MIT** and **NREL** (United States)
- **SERIS** (Singapore)
- **ift Rosenheim**, **MPA**, **BAM**, and national **CEN / ISO** building-code and facade fire-testing committees

Every verifiable submission, whether confirming the benchmark or proposing an improved physical correlation, will be logged transparently in [`VERIFICATION_LEDGER.md`](VERIFICATION_LEDGER.md).

---

## 3. The Falsifiable Benchmark Claim (Issue #1 Nominal Summer Peak)

For a mechanically fixed, rear-ventilated `DIN 18516-1 VHF` BIPV facade with a 50 mm unobstructed ventilated air gap (500 cm²/m cross-sectional area) and two-storey inter-barrier chimney segment height `H_seg = 6.0 m` under nominal clear-sky summer conditions (`G = 800 W/m²`, `T_amb = 28.0 °C`, `v_wind = 1.0 m/s`):

1. Capping the horizontal fire-barrier free opening at **100 cm²/m** imposes an exact **80.0% flow-area contraction** (open-area ratio `0.200`).
2. Under the coupled buoyancy-momentum and four-node radiative-convective energy balance, inserting a sharp-edged 100 cm²/m steel slot (`K_bar = 48.72`) reduces bulk upward air velocity from **0.926 m/s to 0.295 m/s (-68.1%)**.
3. Rear advective heat rejection drops from **125.2 W/m² to 57.2 W/m² (-54.3%)**, forfeiting **54.9%** of the open-gap buoyancy cooling benefit (`4.94 K` of `9.01 K`).
4. Cell operating temperature rises from **54.07 °C to 59.01 °C (+4.94 K nominal peak; +6.93 K at the 95th percentile** across a 9,216-run Saltelli-Sobol and Latin Hypercube sweep).
5. While instantaneous electrical efficiency drops by **1.33%** for a 2T monolithic perovskite-silicon tandem (`-0.25%/K`) versus **2.24%** for crystalline silicon (`-0.35%/K`), halide-perovskite Arrhenius thermal ageing accelerates by **1.37x to 1.57x** (`E_a = 0.60 to 0.85 eV`; **1.41x** at `E_a = 0.65 eV`; **1.45x** at `E_a = 0.70 eV`; **1.70x** at the 95th percentile).
6. Global sensitivity analysis shows external wind speed (`S_1 = 0.595`) and solar irradiance (`S_1 = 0.290`) dominate the heating penalty, whereas static barrier edge-geometry loss uncertainty (`K_mult`) accounts for less than 0.2% of total variance (`S_T = 0.002`).

---

## 4. Reproduce the Benchmark in 10 Seconds

The verification script requires only Python 3 (standard library only, zero external packages):

```bash
python3 challenges/open-reproducibility-challenge-01/verify_issue01_benchmark.py
```

To export machine-readable JSON output for automated CI or laboratory comparison:

```bash
python3 challenges/open-reproducibility-challenge-01/verify_issue01_benchmark.py --json
```

---

## 5. How to Submit an Independent Verification or Critique

1. **GitHub Pull Request or Issue:** Fork `eu-facade-skills`, add your solver summary, assumptions, and numeric delta to [`VERIFICATION_LEDGER.md`](VERIFICATION_LEDGER.md), and open a Pull Request or GitHub Issue tagged `reproducibility-challenge-01`.
2. **Direct Laboratory Submission:** Email your replication note, solver configuration, or critique to **desk@tabernair.com** with subject line `Challenge #01 Verification: [Organisation]`.
3. **Full Derivations & Institutional Access:** Complete equation derivations, Saltelli-Sobol parameter distributions, and institutional research subscriptions are published in [*Coupled Facade Physics* Issue #1 on Substack](https://tabernair.substack.com/p/the-100-cmm-trap-why-europes-fire?utm_source=github&utm_medium=challenge01&utm_campaign=cfp_issue_01). Verified university students and PhD researchers can request academic access by emailing **desk@tabernair.com** from an institutional university email address.
4. **Project-Specific B2B Engineering Audits:** For building-specific coupled thermal-fire-yield audits, VOB/A-neutral tender packs, or lender bankability reviews scoped as Paid B2B consulting (§ 14 BGB, fixed-fee scope on direct request), book a 30-minute scoping call at [cal.com/martinstephen79/30min](https://cal.com/martinstephen79/30min).

---

## 6. Licence, Pre-Test Boundary, and Founder IP Notice

- **Code Licence:** `verify_issue01_benchmark.py` and this documentation are released under the MIT License (**NO PATENT LICENSE GRANTED**).
- **Pre-Test Modelling Boundary:** All benchmark numbers are pre-test analytical and numerical modelling outputs. They do not constitute a statutory fire-protection proof (*Brandschutznachweis*), building-permit submission (*Bauvorlage*, Art. 61 BayBO), or measured laboratory test report.
- **Founder IP Ownership:** Pending patent applications for Tabernair's ventilated `DIN 18516-1 VHF` BIPV facade system are personally owned by Dr Martin Stephen and exclusively licensed to **Tabernair UG (haftungsbeschränkt)** (Erlangen, Germany). Nothing in this challenge grants any licence under any patent, patent application, or proprietary hardware design.
