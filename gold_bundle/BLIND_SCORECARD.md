# Sealed Blind Validation Scorecard — Screened 3D Cored-Sphere Echo (v6.3)

- **Overall Blind Exam Verdict**: **`PASSED ALL 5 BLIND SUITES`**
- **Phase A Sealed Timestamp (UTC)**: `2026-11-28 20:41:21 UTC`
- **Phase A Sealed Predictions SHA-256**: `ed2969baa4df5561e7afb9bbb1ce49c974ec180d152bb21cb3fbc703147aeb32`
- **Anti-Leakage Calibration Firewall**: Blocked `9` calibration datasets + object-level cluster coordinate guard
- **Total Blind Objects Predicted**: `405`

## 1. Head-to-Head Observational Blind Suites (Echo v6.3 vs Pure Newton vs MOND)

| Blind Suite | Catalogues Tested | Objects | Echo v6.3 Dex RMSE | Newton (No DM) Dex RMSE | MOND Dex RMSE | Echo Obs/Pred Median | Echo Beat Newton | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `GALAXY_ROTATION` | `J/MNRAS/495/58` | 160 | **`0.089`** | `0.280` | `0.090` | `1.030` | `81.2%` | **PASS** |
| `STRONG_LENSING_2D_ABEL` | `J/ApJ/806/185`, `J/MNRAS/488/3745` | 165 | **`0.193`** | `0.366` | `0.210` | `1.341` | `91.5%` | **PASS** |
| `XRAY_CLUSTERS_AND_GROUPS` | `J/MNRAS/474/1065` | 80 | **`0.168`** | `0.864` | `0.300` | `1.161` | `100.0%` | **PASS** |

## 2. Out-of-Grid Solar System Ephemeris (All 8 Planets) & 160-Mode High-k CMB Test

| Planet | Orbit (AU) | Echo Fractional Drift (`dg/g_N`) | Unscreened MOND Drift (`dg/g_N`) | Ephemeris Safety Bound | Echo Status | MOND Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Mercury | 0.39 | `5.63e-309` | `3.03e-09` | `< 1.0e-10` | **PASS** | FAIL |
| Venus | 0.72 | `1.05e-308` | `1.06e-08` | `< 1.0e-10` | **PASS** | FAIL |
| Earth | 1.00 | `1.45e-308` | `2.02e-08` | `< 5.0e-11` | **PASS** | FAIL |
| Mars | 1.52 | `2.21e-308` | `4.70e-08` | `< 5.0e-11` | **PASS** | FAIL |
| Jupiter | 5.20 | `7.56e-308` | `5.48e-07` | `< 1.0e-09` | **PASS** | FAIL |
| Saturn | 9.55 | `1.39e-307` | `1.85e-06` | `< 1.0e-09` | **PASS** | FAIL |
| Uranus | 19.22 | `2.79e-307` | `7.47e-06` | `< 5.0e-08` | **PASS** | FAIL |
| Neptune | 30.11 | `4.38e-307` | `1.83e-05` | `< 5.0e-08` | **PASS** | FAIL |

- **160-Mode High-k CMB Acoustic Solver (`k <= 0.32 Mpc^-1`)**:
  - **Echo v6.3 (`kappa_cmb_dust = 5.364`)**: `R_12 = 1.69`, `R_32 = 1.512`, `R_42 = 0.857` -> **PASS**
  - **Pure Baryons Only (`kappa_cmb_dust = 0.0`)**: `R_12 = 1.036`, `R_32 = 0.802` -> **FAILS 3rd Peak (`< 1.05`)**
