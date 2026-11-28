# Loop Cycle #33 [ROTATION_CURVE]: Auto_HI_observations_of_LSB_galaxies_(Matthews+ (`J/A+A/365/1`)
*Source: `vizier.cfa.harvard.edu` | Model: `gemini-4-hydrogen (HIGH, Key #1)` | Items/Rows: `32` | Benchmark Gate: `PASS [Saturn=67138x, AWES=95.16% (n=289), LT_RMSE=14.96km/s (n=15)]`*

## 1. Sources / Columns Identified
J/A+A/365/1/table2 (16 rows): Name, n_Name, rms, Fmax, W20, u_W20, W50, u_W50, HRV, e_HRV, SHI, e_SHI, S/N, Notes. J/A+A/365/1/table4 (16 rows): Name, n_Name, W20c, W50c, VLSR, Dist, logMHI, MHI/LB, DHI, u_DHI.

## 2. Multi-Regime & Relativistic Assessment
This Matthews et al. (2001) VizieR catalogue provides global single-dish HI detections for 16 low surface brightness (LSB) and giant LSB galaxies, including Malin-1 (Dist = 329.0 Mpc, logMHI = 10.66, W50c = 269 km/s), UGC 6614 (logMHI = 10.42, W50c = 248 km/s), and F 568-6 (logMHI = 10.52, W50c = 374 km/s). Across the sample, Dist spans 25.8 to 329.0 Mpc, logMHI spans 9.40 to 10.85 (mean 10.17), MHI/LB spans 0.17 to 1.72 (mean 0.75), and corrected line widths W50c span 83 to 461 km/s (mean 272.1 km/s), with HI diameters DHI recorded for 10 systems (1.3 to 6.0 arcmin). However, the tables contain neither spatially resolved rotation curves V_obs(R), optical/HI inclinations i required to deproject W50c into V_flat, nor radial baryonic surface density profiles to evaluate V_bar(R), g_bar(R), and core radius Rc. Consequently, no out-of-sample RMSE test can be performed against our weak-field screened 3D cored-sphere echo law, and all live benchmarks remain unchanged (Saturn ratio = 67137.7, AWES pass = 95.16% across 289 galaxies with overshoot RMSE = 5.54 km/s, LITTLE THINGS RMSE = 14.96 km/s across 15 dwarfs).

## 3. Single Refinement & Verdict (`CATALOG_METADATA_ONLY`)
Hold all weak-field parameters strictly at baseline (no new free parameters and no parameter shift) because global single-dish HI line widths without inclinations or radial mass decomposition cannot constrain g_dag, g_screen, Rc, or f_macro(R). Retain the relativistic AeST-like screened scalar-vector completion unchanged while prioritising resolved 2D kinematic and cluster/lensing mass-profile catalogues.
