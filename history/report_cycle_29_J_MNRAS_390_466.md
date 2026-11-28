# Loop Cycle #29 [ROTATION_CURVE]: GHASP_Halpha_Kinematics_Epinat2008 (`J/MNRAS/390/466`)
*Source: `vizier.cfa.harvard.edu` | Model: `gemini-3.8-flash (HIGH, Key #1)` | Items/Rows: `3203` | Benchmark Gate: `PASS [Saturn=67138x, AWES=95.16% (n=289), LT_RMSE=14.96km/s (n=15)]`*

## 1. Sources / Columns Identified
J/MNRAS/390/466/galaxies: Name, rot, T, MType, Dist (Mpc), i (deg), D25 (arcmin), Vmax (km/s), Vsys (km/s), chi2; J/MNRAS/390/466/tablef: Name, r (kpc), e_r (kpc), r2 (arcsec), e_r2 (arcsec), Vrot (km/s), e_Vrot (km/s), Nbins, Side

## 2. Multi-Regime & Relativistic Assessment
The GHASP survey (Epinat et al. 2008, MNRAS, 390, 466) presents high-resolution Fabry-Pérot H-alpha kinematic profiles for 203 spiral and irregular galaxies, comprising 3000 deprojected radial bins in tablef. While this catalogue provides empirical total rotation velocities Vrot(r) and formal measurement errors e_Vrot(r) across dwarf to massive late-type systems, it tabulates solely kinematic data without publishing decomposed baryonic mass models (resolved gas velocity Vgas(r), stellar disc velocity Vdisk(r), and bulge velocity Vbul(r)). In our zero-dark-matter framework, the screened 3D cored-sphere echo equation requires local baryonic acceleration g_bar(R) = V_bar^2(R)/R to evaluate the screening attenuation exp(-g_bar/g_screen) and the cored echo boost [1 - (Rc/R)*arctan(R/Rc)]. Without co-registered baryonic decompositions from 21 cm HI and NIR/optical surface photometry, testing against tablef directly would require unconstrained stellar mass-to-light profiles, which strictly violates our anti-overfitting protocol.

From the relativistic field-theory perspective, our covariant action S = int d^4x sqrt(-g) [ R/(16*pi*G) + (1/(16*pi*G)) * F(Q, Y) * exp(-|grad Phi|/g_screen) + lambda*(A_mu A^mu + 1) + L_matter ] remains completely robust. Gravitational waves propagate at c_T = c, fulfilling the strict GW170817 constraint |c_T/c - 1| < 1e-15 via unit-norm timelike vector coupling A_mu. The screening factor evaluated at the Solar System scale maintains g_Sun / g_screen = 67,137.7 >> 100, suppressing any fifth force well beneath the 2026 Cassini DE440 quadrupole ceiling |Q_2| << 1.6e-27 s^-2. Furthermore, the unit PPN parameter gamma = 1 ensures identical null geodesics for gravitational lensing (Phi = Psi) without requiring phenomenological halo fitting.

Because GHASP tablef lacks the requisite baryonic decomposition tables, we record this catalogue as observational kinematic metadata and retain our benchmark parameters. All frozen baseline scores—including SPARC 175 LTG 5-fold CV (22.29 km/s RMSE), AWES 95.16% pass rate, and LITTLE THINGS out-of-sample RMSE (14.96 km/s)—remain unregressed and fully preserved.

## 3. Single Refinement & Verdict (`CATALOG_METADATA_ONLY`)
Retain frozen baseline parameters (g_dag = 1.28825e-10 m/s^2, g_screen = 9.625e-10 m/s^2, y_disk = 0.435, y_etg = 0.854, f_macro = 1.0) as GHASP lacks decomposed baryonic velocity components.
