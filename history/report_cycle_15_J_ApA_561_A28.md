# Loop Cycle #15 [ROTATION_CURVE]: Auto_WSRT_HI_data_cubes_of_the_dwarf_galaxy_UGC (`J/A+A/561/A28`)
*Mirror: `vizier.cfa.harvard.edu` | Model: `gemini-4-hydrogen (HIGH)` | Rows: `2` | Benchmark Gate: `PASS [Saturn=67138x, AWES=95.16% (n=289), LT_RMSE=14.96km/s (n=15)]`*

## 1. Columns & Units Identified
FITS cube header metadata only: RAJ2000 (deg), DEJ2000 (deg), Scale (arcsec/pixel), Nx/Ny/Nz (pixels/channels), VHl/VHu/dVH (heliocentric velocity bounds and channel width in km/s), FileName, fits. Zero radial rotation curve or baryonic mass columns.

## 2. Multi-Regime Physics Assessment
VizieR catalogue J/A+A/561/A28 (table `list`) comprises solely two metadata rows indexing WSRT HI FITS data cubes (`UA105_0.4.fits` and `UA105_0.fits`) for the dwarf galaxy UGCA 105, reporting sky coordinates, cube dimensions (512 x 512 x 82/164), pixel scales (4 and 7 arcsec), and heliocentric velocity bounds (-8.56 to 327.38 km/s). Because no extracted radial rotation velocities V_rot(R), inclinations, distances, HI surface densities, or stellar photometric profiles are tabulated, it is impossible to compute V_bar(R), the cored-sphere echo radius Rc, or the screening exponential exp(-g_bar / g_screen) for a quantitative test of our Screened 3D Cored-Sphere Echo model.

Consequently, our multi-dataset baseline remains strictly unchanged and continues to satisfy all safety and consistency guardrails. On the archived dynamical benchmarks, the current universal parameters (g_dag = 1.28825e-10 m/s^2, g_screen = 9.625e-10 m/s^2, kappa = 0.5492, beta = -0.0366, y_disk_spiral = 0.435, y_etg_spheroid = 0.854, cluster_scale_boost = 1.0, R_macro_kpc = 200.0 kpc) maintain a 95.16% pass rate across 289 AWES HI galaxies (5.54 km/s overshoot RMSE) and 14.96 km/s RMSE across 15 well-inclined LITTLE THINGS dwarf galaxies. At Saturn's orbit (9.58 AU), g_Sun / g_screen = 67137.7 >> 100, preserving Solar System Cassini safety, whilst at z ~ 1100 the unscreened low-acceleration regime (g_bar << g_screen) remains conceptually compatible with the ~5.4x primordial gravitational enhancement required by Planck CMB acoustic peaks without disturbing Big Bang Nucleosynthesis.

## 3. Single Refinement & Verdict (`CATALOG_METADATA_ONLY`)
No refinement proposed; hold baseline parameters because J/A+A/561/A28 provides only FITS cube header metadata without radial kinematic or baryonic mass tables.
