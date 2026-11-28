# Loop Cycle #65 [ROTATION_CURVE]: Auto_GHASP:_H{alpha}_data_cubes_for_153_galaxies_(Epi (`J/MNRAS/401/2113`)
*Source: `vizier.cfa.harvard.edu` | Model: `gemini-4-hydrogen (HIGH, Key #2)` | Items/Rows: `918` | Benchmark Gate: `PASS [Saturn=67138x, CMB_R32=1.496, AWES=94.46%, LT=14.96km/s, SLACS_Abel=0.195dex, Clusters=0.06dex]`*

## 1. Sources / Columns Identified
tableb1 (153 rows: Galaxy, i, PA, D25/2, BMAG, Vmaxc, e_Vmaxc, sigma, Vm/sig, Sin); models (612 rows: Mod [exp/iso/flat/atan], Galaxy, i, PA, rt, Vt, Vmaxc, sigma, Vm/sig, DVm, Sin); tableb6 (153 rows: Galaxy, B, Vmaxc, sig0, sig0min, Vm/sig, DVm, Rlast).

## 2. Multi-Regime & Relativistic Assessment
J/MNRAS/401/2113 (Epinat et al. GHASP H-alpha Fabry-Perot survey) supplies global inclination-corrected maximum velocities (Vmaxc, median 145 km/s), velocity dispersions (sigma, median 24 km/s), B-band absolute magnitudes (BMAG, median -19.8 mag), and four parametric kinematic curve fits (exp, iso, flat, atan) across 153 galaxies, alongside beam-smearing summaries in tableb6. Crucially, the catalogue lacks resolved multi-radius rotation curves V_obs(R), stellar surface-brightness profiles, and HI gas mass distributions needed to compute V_bar(R) and M_atoms(R). Consequently, it cannot test or constrain the 3D cored-sphere echo equation or alter any of the six passing live Python gates: Saturn Cassini/DE440 Q2 safety (ratio 67137.7, g_Sun/g_screen >> 100), GW170817 exact tensor speed c_T = c, AWES 289 spirals (94.46% pass, overshoot RMSE 5.66 km/s), LITTLE THINGS 15 dwarfs (14.96 km/s RMSE), SLACS 70 2D Abel-projected strong lenses (PPN gamma = 1, 0.195 dex RMSE), 306 X-ray/Planck clusters (0.060 dex overall; 0.069 dex on 186 Liu+ train vs 0.040 dex on 120 Planck-ESZ holdout), and conformal-Newtonian CMB ODE integration (R_32 = 1.496 > 1.05).

## 3. Single Refinement & Verdict (`CATALOG_METADATA_ONLY`)
None warranted from summary GHASP kinematic metadata; retain the v6.3 baseline parameters without modification until resolved baryonic mass profiles (stellar + HI) are ingested.
