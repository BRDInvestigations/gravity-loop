# Validated Amendments & Parameter Evolution Log

## Accepted Upgrades (Passed Python Non-Regression Gate)
- Baseline SPARC 175 LTG 5-fold CV (22.29 km/s RMSE)
- ETG old-stellar M/L = 0.854 via LOOCV (50.48 km/s RMSE)
- Cycle #57 [Pillar #6 Auto-Calibration]: cluster_scale_boost=2.05, R_macro_kpc=180.0 fitted strictly on Liu+186 train (RMSE=0.069 dex) and verified out-of-sample on Planck-ESZ 120 holdout (RMSE=0.040 dex); all 5 other pillars intact.

## Parameter Snapshot History (Before Each Amendment)
```json
[
  {
    "cycle": 57,
    "regime": "GALAXY_CLUSTER_SPLIT_CALIBRATION",
    "g_dag_ms2": 1.28825e-10,
    "g_screen_ms2": 9.625e-10,
    "cluster_scale_boost": 1.0,
    "R_macro_kpc": 200.0,
    "kappa_cmb_dust": 5.364
  }
]
```

## Rejected Hypotheses (Blocked by Anti-Overfitting Critic)
- Linear gas-metallicity M/L boost on THINGS (+4.96 km/s worse OOS)
