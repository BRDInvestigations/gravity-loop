# Screened 3D Cored-Sphere Echo — Living Theory & Relativistic Dossier

*Auto-compiled UTC: `2026-11-28 19:11` | Version: `v6.3_SelfHealing_6Pillar_ODE_Abel_Cluster_Echo`*

## 1. Active Galactic & Cluster Force Law (Zero Dark Matter, Zero Per-Object Tuning)
$$V_{\text{tot}}^2(R) = V_{\text{bar}}^2(R) + \sqrt{G M_{\text{atoms}} g_\dagger}\left[1 - \frac{R_c}{R}\arctan\left(\frac{R}{R_c}\right)\right]f_{\text{macro}}(R)\exp\left(-\frac{g_{\text{bar}}}{g_{\text{screen}}}\right)$$

- `g_dag_ms2` = `1.28825e-10` m/s²
- `g_screen_ms2` = `9.6250e-10` m/s²
- `kappa` = `0.5492`, `beta` = `-0.0366`
- `y_disk_spiral` = `0.435`, `y_etg_spheroid` = `0.854`
- `cluster_scale_boost` = `2.05` (`R_macro_kpc` = `180.0` kpc)
- `kappa_cmb_dust` = `5.364` ($\omega_K / \omega_b$ in CMB ODE solver)

## 2. Working Covariant Relativistic Action Candidate
> S = int d^4x sqrt(-g) [ R/(16*pi*G) + (1/(16*pi*G)) * F(Q, Y) * exp(-|grad Phi|/g_screen) + lambda*(A_mu A^mu + 1) + L_matter ] — baseline screened scalar-vector (AeST-like) ansatz satisfying c_T = c (GW170817), PPN gamma = 1 (lensing), and exponential Solar System screening.

### Relativistic & Cosmological Constraint Status
- **gw170817_ct_equals_c**: `True`
- **cassini_de440_q2_safe**: `True`
- **ppn_gamma_unity_lensing**: `True`
- **cmb_acoustic_roadmap**: `Dust-like vector/scalar mode K(Q) in progress`

## 3. Live 6-Pillar Python Numerical Verification
- **saturn_ratio**: `67137.7`
- **saturn_safe**: `True`
- **cmb_r12_peak1_peak2**: `1.701`
- **cmb_r32_peak3_peak2**: `1.496`
- **cmb_third_peak_pass**: `True`
- **awes_n**: `289`
- **awes_pass_pct**: `94.46`
- **awes_overshoot_rmse**: `5.66`
- **little_things_n**: `15`
- **little_things_rmse**: `14.96`
- **slacs_lenses_n**: `70`
- **slacs_abel_dex_rmse**: `0.195`
- **clusters_xray_n**: `306`
- **clusters_obs_pred_median**: `1.008`
- **clusters_xray_dex_rmse**: `0.06`
- **clusters_train_n**: `186`
- **clusters_train_dex_rmse**: `0.069`
- **clusters_holdout_n**: `120`
- **clusters_holdout_dex_rmse**: `0.04`
- **clusters_gate_pass**: `True`
