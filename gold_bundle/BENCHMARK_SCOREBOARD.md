# Live 5-Pillar Self-Rectifying Model Scoreboard

*Last Updated (UTC): `2026-11-28 17:26` | Version: `v6.1_TextbookEngine_5Pillar_ODE_Abel_Echo`*

## Active Universal Constants (Zero Per-Object Tuning)
| Parameter | Current Value | Role |
| :--- | :---: | :--- |
| `g_dag_ms2` | `1.28825e-10` m/s² | Universal galactic echo acceleration scale |
| `g_screen_ms2` | `9.6250e-10` m/s² | Strong-gravity screening cutoff |
| `kappa` / `beta` | `0.5492` / `-0.0366` | 3D cored-sphere geometry constants |
| `y_disk_spiral` / `y_etg_spheroid` | `0.435` / `0.854` | Stellar mass-to-light ratios |
| `cluster_scale_boost` (`R_macro_kpc`) | `1.0` (`200.0` kpc) | Cluster-scale macroscopic coherence factor |
| `kappa_cmb_dust` | `5.364` | Relativistic $K(Q)$ CMB dust-to-baryon ratio ($\omega_K / \omega_b$) |

## Live Python Multi-Regime & Differential-Equation Verification
- **saturn_ratio**: `67137.7`
- **saturn_safe**: `True`
- **cmb_r12_peak1_peak2**: `1.701`
- **cmb_r32_peak3_peak2**: `1.496`
- **cmb_third_peak_pass**: `True`
- **awes_n**: `289`
- **awes_pass_pct**: `95.16`
- **awes_overshoot_rmse**: `5.54`
- **little_things_n**: `15`
- **little_things_rmse**: `14.96`
- **slacs_lenses_n**: `70`
- **slacs_abel_dex_rmse**: `0.2`
- **clusters_xray_n**: `306`
- **clusters_obs_pred_median**: `1.751`
- **clusters_xray_dex_rmse**: `0.252`
- **clusters_gate_pass**: `False`

## Accepted Self-Rectifications
- Baseline SPARC 175 LTG 5-fold CV (22.29 km/s RMSE)
- ETG old-stellar M/L = 0.854 via LOOCV (50.48 km/s RMSE)
