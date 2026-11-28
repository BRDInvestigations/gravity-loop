import os, sys, json, re, time
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from astroquery.vizier import Vizier
from google import genai
from google.genai import types

os.makedirs("data", exist_ok=True)
os.makedirs("history", exist_ok=True)

HISTORY_PATH    = "history/loop_history.jsonl"
STATE_PATH      = "history/model_state.json"
SUMMARY_PATH    = "history/SUMMARY.md"
SCOREBOARD_PATH = "history/BENCHMARK_SCOREBOARD.md"

CYCLES_PER_RUN = int(os.environ.get("CYCLES_PER_RUN", "5"))

# Multi-regime seed catalogues: Rotation Curves, Strong Lensing, and Galaxy Clusters
SEED_CATALOGS = [
    {"id": "J/AJ/136/2563",   "regime": "ROTATION_CURVE", "name": "THINGS_Sample_Walter2008"},
    {"id": "J/ApJ/806/185",   "regime": "GRAV_LENSING",   "name": "Strong_Lensing_SLACS_Regime"},
    {"id": "J/A+A/461/397",   "regime": "GALAXY_CLUSTER", "name": "Galaxy_Clusters_Xray_Virial"},
    {"id": "J/A+A/678/A208",  "regime": "ROTATION_CURVE", "name": "Gaia_DR3_MilkyWay_Jiao2023"},
    {"id": "J/A+A/540/A106",  "regime": "GALAXY_CLUSTER", "name": "Xray_Clusters_VelDisp_SigmaV"},
    {"id": "J/MNRAS/466/392", "regime": "ROTATION_CURVE", "name": "SUPERTHINGS_Dwarfs_Iorio2017"},
]

# Healthy CDS-recommended VizieR mirrors while Strasbourg recovers
VIZIER_SERVERS = [
    "vizier.cfa.harvard.edu",
    "vizier.idia.ac.za",
    "vizier.china-vo.org",
    "vizier.nao.ac.jp",
]

# Free-Tier Frontier Cascade (set PAID_TIER=1 in GitHub Vars if you later enable paid Neon/Carbon API billing)
if os.environ.get("PAID_TIER", "0") == "1":
    MODEL_CASCADE = [
        ("gemini-4-neon",         "HIGH", 65536),
        ("gemini-4-carbon",       "HIGH", 65536),
        ("gemini-4-hydrogen",     "HIGH", 65536),
        ("gemini-3.8-flash",      "HIGH", 32768),
    ]
else:
    MODEL_CASCADE = [
        ("gemini-4-hydrogen",     "HIGH", 65536),
        ("gemini-3.8-flash",      "HIGH", 32768),
        ("gemini-3.5-flash-lite", "HIGH", 32768),
    ]

SYSTEM_PHYSICS_PROMPT = """
You are our Lead Theoretical Astrophysicist and Strict Anti-Overfitting Critic testing and self-rectifying our dark-matter-free gravity framework across ALL observational regimes:

1. Multi-Scale Screened 3D Cored-Sphere Echo Equation:
   V_tot^2(R) = V_bar^2(R) + sqrt(G * M_atoms * g_dag) * [1 - (Rc/R)*arctan(R/Rc)] * f_macro(R) * exp(-g_bar / g_screen)
   where the scale-separated macroscopic coherence factor is:
   f_macro(R) = 1 + (cluster_scale_boost - 1) * (R / R_macro_kpc)^2 / (1 + (R / R_macro_kpc)^2)
   with R_macro_kpc ~ 200 kpc (default cluster_scale_boost = 1.0 until cluster data justifies > 1.0; for R <= 20 kpc galaxy leakage is < 0.35%).

2. Relativistic Effective Lensing & Cluster Mass Extension (Weak-Field Metric g_eff = V_tot^2 / R):
   M_eff(R) = R * V_tot^2(R) / G
   For galaxy clusters, isothermal 1D velocity dispersion scales as sigma_v ~ sqrt(V_tot^2(R_500) / 3).

3. Early-Universe CMB Consistency Guardrail:
   Any structural refinement must remain conceptually compatible with Planck CMB acoustic bounds (Omega_b*h^2 ~ 0.0224 vs Omega_m*h^2 ~ 0.143 at z ~ 1100, requiring an effective ~5.4x gravitational enhancement in ultra-diffuse primordial perturbations without violating Big Bang Nucleosynthesis).

4. Non-Negotiable Anti-Overfitting & Safety Locks (Enforced Automatically in Python):
   - ZERO dark matter halos and ZERO per-object free tuning parameters.
   - Solar System Cassini Safety Lock: At Saturn's orbit (R = 9.58 AU, g_Sun = 6.462e-5 m/s^2), g_Sun / g_screen_ms2 MUST remain > 100.
   - Multi-Dataset Non-Regression Gate: Any proposed universal parameter update is automatically cross-checked in Python against saved LITTLE THINGS well-inclined dwarfs AND the 289 clean AWES HI galaxies (cumulative radial M_gas(R) floor) before being accepted.
   - Only output verdict = "ACCEPT_CANDIDATE" when the dataset contains genuine quantitative measurements (radial rotation curves, Einstein radii / lensing masses, or cluster X-ray/sigma_v masses) that support a universal improvement without breaking prior benchmarks; otherwise output "HOLD_BASELINE" or "CATALOG_METADATA_ONLY".
   - Write your assessment in rigorous UK English and output strictly valid JSON matching the requested schema.
""".strip()

DEFAULT_STATE = {
    "equation_version": "v2.0_SelfRectifying_MultiRegime_3D_Echo",
    "g_dag_ms2": 1.28825e-10,
    "g_screen_ms2": 9.625e-10,
    "kappa": 0.5492,
    "beta": -0.0366,
    "y_disk_spiral": 0.435,
    "y_etg_spheroid": 0.854,
    "cluster_scale_boost": 1.0,
    "R_macro_kpc": 200.0,
    "accepted_upgrades": [
        "Baseline SPARC 175 LTG 5-fold CV (22.29 km/s RMSE)",
        "ETG old-stellar M/L = 0.854 via LOOCV (50.48 km/s RMSE)"
    ],
    "rejected_hypotheses": [
        "Linear gas-metallicity M/L boost on THINGS (+4.96 km/s worse OOS)"
    ],
    "state_history": [],
    "exhausted_keywords": [],
    "last_benchmark_scores": {},
    "regime_keywords": {
        "ROTATION_CURVE": [
            "galaxy rotation curve HI",
            "dwarf galaxy kinematics rotation",
            "low surface brightness galaxy rotation",
            "Halpha Fabry-Perot rotation curves",
            "spiral galaxy mass models HI",
        ],
        "GRAV_LENSING": [
            "strong gravitational lensing Einstein radius",
            "SLACS lens galaxies velocity dispersion",
            "galaxy-galaxy weak lensing mass",
            "gravitational lens mass-to-light ratio",
        ],
        "GALAXY_CLUSTER": [
            "galaxy cluster X-ray mass velocity dispersion",
            "HIFLUGCS galaxy clusters gas mass",
            "galaxy cluster weak lensing hydrostatic mass",
            "Abell cluster velocity dispersion gas mass",
        ],
    },
}

def load_or_init_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        merged = {**DEFAULT_STATE, **loaded}
        if "regime_keywords" not in loaded:
            merged["regime_keywords"] = json.loads(json.dumps(DEFAULT_STATE["regime_keywords"]))
        if "exhausted_keywords" not in loaded:
            merged["exhausted_keywords"] = []
        if "R_macro_kpc" not in loaded:
            merged["R_macro_kpc"] = 200.0
        return merged
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_STATE, f, indent=2)
    return json.loads(json.dumps(DEFAULT_STATE))

def save_state(state):
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

def iter_jsonl_safe(path):
    """Corruption-proof JSONL parser: handles joined JSON objects on a single line without crashing."""
    if not os.path.exists(path):
        return []
    records = []
    decoder = json.JSONDecoder()
    with open(path, "r", encoding="utf-8") as f:
        for line_no, raw in enumerate(f, 1):
            s = raw.strip()
            idx = 0
            while idx < len(s):
                while idx < len(s) and s[idx].isspace():
                    idx += 1
                if idx >= len(s):
                    break
                try:
                    obj, next_idx = decoder.raw_decode(s, idx)
                    if isinstance(obj, dict):
                        records.append(obj)
                    idx = next_idx
                except Exception:
                    print(f"Warning: skipped malformed JSON fragment at {path} line {line_no}")
                    break
    return records

def load_history_meta():
    if not os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "w", encoding="utf-8") as f:
            f.write(json.dumps({
                "cycle": 0, "dataset": "SPARC_LTG_175",
                "vizier_id": "J/AJ/152/157", "status": "BASELINE_FROZEN"
            }) + "\n")
    recs = iter_jsonl_safe(HISTORY_PATH)
    tested = {"J/AJ/152/157"}
    max_cycle = 0
    for r in recs:
        vid = r.get("vizier_id", "")
        if vid:
            tested.add(vid)
        c = r.get("cycle")
        if isinstance(c, int) and c > max_cycle:
            max_cycle = c
    return tested, max_cycle

def check_saturn_safety(g_screen_ms2):
    g_saturn = 6.462e-5
    return (g_screen_ms2 > 0) and ((g_saturn / g_screen_ms2) > 100.0)

def compute_saved_benchmarks(params):
    """
    Runs pure Python quantitative evaluation of any parameter set against ALL
    locally archived benchmark datasets in data/ (AWES 289 clean galaxies +
    LITTLE THINGS well-inclined dwarfs + Saturn Cassini lock).
    """
    g_dag   = float(params.get("g_dag_ms2", 1.28825e-10))
    g_scr   = float(params.get("g_screen_ms2", 9.625e-10))
    alpha_c = float(params.get("cluster_scale_boost", 1.0))
    r_mac   = float(params.get("R_macro_kpc", 200.0))

    G_9 = 4300.917
    conv_acc = 1e6 / 3.08567758e19
    g_saturn = 6.462e-5
    scores = {
        "saturn_ratio": round(g_saturn / g_scr, 1) if g_scr > 0 else 0.0,
        "saturn_safe": check_saturn_safety(g_scr),
    }

    # 1. AWES 289 Clean Galaxies (integrated cumulative radial HI gas floor)
    awes_g = "data/J_ApA_714_A250_galaxies.csv"
    awes_k = "data/J_ApA_714_A250_kinem.csv"
    awes_d = "data/J_ApA_714_A250_density.csv"
    if os.path.exists(awes_g) and os.path.exists(awes_k):
        try:
            gal = pd.read_csv(awes_g)
            kin = pd.read_csv(awes_k)
            if os.path.exists(awes_d):
                den = pd.read_csv(awes_d).sort_values(["AWES", "rad-kpc"])
                cum_rows = []
                for aid, grp in den.groupby("AWES", sort=False):
                    r = grp["rad-kpc"].values
                    sig = grp["SigmaHI"].values * 1e-3
                    m_c = np.zeros_like(r)
                    if len(r) > 0:
                        m_c[0] = 1.33 * np.pi * (r[0]**2) * sig[0]
                        for j in range(1, len(r)):
                            m_c[j] = m_c[j - 1] + 1.33 * np.pi * (r[j] + r[j - 1]) * 0.5 * (sig[j] + sig[j - 1]) * (r[j] - r[j - 1])
                    for rv, mv in zip(r, m_c):
                        cum_rows.append((aid, rv, mv))
                df_cum = pd.DataFrame(cum_rows, columns=["AWES", "rad-kpc", "Mgas_cum_1e9"])
                m = kin.merge(df_cum, on=["AWES", "rad-kpc"], how="left")
            else:
                m = kin.copy()
                m["Mgas_cum_1e9"] = np.nan

            outer = m.sort_values("rad-kpc").groupby("AWES", sort=False).tail(1).merge(
                gal[["AWES", "IncKin", "Inter", "Nrings", "MHI", "DHI"]], on="AWES", how="inner"
            )
            clean = outer[(outer["IncKin"] >= 40) & (outer["IncKin"] <= 85) & (outer["Inter"] == 0) & (outer["Nrings"] >= 4)].copy()
            if len(clean) >= 50:
                mgas = clean["Mgas_cum_1e9"].fillna(1.33 * clean["MHI"]).clip(lower=0.0)
                r_kpc = clean["rad-kpc"].clip(lower=0.1)
                rc = (0.25 * clean["DHI"]).clip(lower=1.0).fillna(3.0)
                vgas_n = np.sqrt(G_9 * mgas / r_kpc)
                gb = (vgas_n**2 / r_kpc) * conv_acc
                x = r_kpc / rc
                s3d = 1.0 - (1.0 / x) * np.arctan(x)
                f_mac = 1.0 + (alpha_c - 1.0) * ((r_kpc / r_mac)**2) / (1.0 + (r_kpc / r_mac)**2)
                w_scr = np.exp(-np.minimum(gb / g_scr, 700.0))
                v_floor = np.sqrt(vgas_n**2 + np.sqrt(G_9 * mgas * (g_dag / conv_acc)) * s3d * f_mac * w_scr)
                scores["awes_n"] = int(len(clean))
                scores["awes_pass_pct"] = round(float((v_floor <= clean["Vcirc"] + clean["e_Vcirc"]).mean()) * 100.0, 2)
                scores["awes_overshoot_rmse"] = round(float(np.sqrt(np.mean(np.maximum(0.0, v_floor - clean["Vcirc"])**2))), 2)
        except Exception as e:
            scores["awes_error"] = str(e)[:100]

    # 2. LITTLE THINGS Well-Inclined Dwarfs (i >= 50 deg outer V(Rmax) check)
    lt_g = "data/J_AJ_149_180_galaxies.csv"
    if os.path.exists(lt_g):
        try:
            lt = pd.read_csv(lt_g)
            if all(c in lt.columns for c in ["i", "Rmax", "Mgas", "MstarK"]):
                vcol = "V(Rmax)" if "V(Rmax)" in lt.columns else ("V_Rmax_" if "V_Rmax_" in lt.columns else None)
                if vcol:
                    sub = lt[(lt["i"] >= 50.0) & (lt[vcol] > 0) & (lt["Rmax"] > 0)].copy()
                    if len(sub) >= 5:
                        m_atoms = (sub["Mgas"].fillna(0.0) + sub["MstarK"].fillna(0.0)) * 1e-2  # 10^7 -> 10^9 M_sun
                        r_kpc = sub["Rmax"].clip(lower=0.1)
                        v_bar = np.sqrt(G_9 * m_atoms / r_kpc)
                        gb = (v_bar**2 / r_kpc) * conv_acc
                        rc = (0.30 * r_kpc).clip(lower=0.3)
                        x = r_kpc / rc
                        s3d = 1.0 - (1.0 / x) * np.arctan(x)
                        f_mac = 1.0 + (alpha_c - 1.0) * ((r_kpc / r_mac)**2) / (1.0 + (r_kpc / r_mac)**2)
                        w_scr = np.exp(-np.minimum(gb / g_scr, 700.0))
                        v_pred = np.sqrt(v_bar**2 + np.sqrt(G_9 * m_atoms * (g_dag / conv_acc)) * s3d * f_mac * w_scr)
                        scores["little_things_n"] = int(len(sub))
                        scores["little_things_rmse"] = round(float(np.sqrt(np.mean((sub[vcol] - v_pred)**2))), 2)
        except Exception as e:
            scores["lt_error"] = str(e)[:100]

    return scores

def evaluate_python_benchmark_gate(curr_state, cand_params):
    """
    Non-regression self-rectification gate: compares candidate parameters side-by-side
    against current state across Saturn Cassini + AWES 289 + LITTLE THINGS dwarfs.
    """
    g_dag   = float(cand_params.get("g_dag_ms2", curr_state["g_dag_ms2"]))
    g_scr   = float(cand_params.get("g_screen_ms2", curr_state["g_screen_ms2"]))
    alpha_c = float(cand_params.get("cluster_scale_boost", curr_state.get("cluster_scale_boost", 1.0)))
    r_mac   = float(cand_params.get("R_macro_kpc", curr_state.get("R_macro_kpc", 200.0)))

    if not check_saturn_safety(g_scr):
        return False, "REJECTED: Failed Saturn Cassini Solar System safety lock.", {}
    if not (0.5e-10 <= g_dag <= 3.0e-10):
        return False, f"REJECTED: g_dag_ms2={g_dag:.3e} outside physical bounds.", {}
    if not (0.5 <= alpha_c <= 5.0):
        return False, f"REJECTED: cluster_scale_boost={alpha_c:.2f} outside physical bounds [0.5, 5.0].", {}
    if not (80.0 <= r_mac <= 1000.0):
        return False, f"REJECTED: R_macro_kpc={r_mac:.1f} outside scale-separation bounds [80, 1000] kpc.", {}

    base_sc = compute_saved_benchmarks(curr_state)
    cand_sc = compute_saved_benchmarks(cand_params)

    if "awes_pass_pct" in base_sc and "awes_pass_pct" in cand_sc:
        min_allowed = max(92.0, base_sc["awes_pass_pct"] - 1.0)
        if cand_sc["awes_pass_pct"] < min_allowed:
            return False, f"REJECTED: AWES pass rate dropped {base_sc['awes_pass_pct']}% -> {cand_sc['awes_pass_pct']}%.", cand_sc

    if "little_things_rmse" in base_sc and "little_things_rmse" in cand_sc:
        if cand_sc["little_things_rmse"] > base_sc["little_things_rmse"] + 0.75:
            return False, f"REJECTED: LITTLE THINGS RMSE worsened {base_sc['little_things_rmse']} -> {cand_sc['little_things_rmse']} km/s.", cand_sc

    parts = [f"Saturn={cand_sc['saturn_ratio']:.0f}x"]
    if "awes_pass_pct" in cand_sc:
        parts.append(f"AWES={cand_sc['awes_pass_pct']}% (n={cand_sc['awes_n']})")
    if "little_things_rmse" in cand_sc:
        parts.append(f"LT_RMSE={cand_sc['little_things_rmse']}km/s (n={cand_sc['little_things_n']})")
    return True, "PASS [" + ", ".join(parts) + "]", cand_sc

def write_benchmark_scoreboard(state, scores):
    with open(SCOREBOARD_PATH, "w", encoding="utf-8") as f:
        f.write("# Live Self-Rectifying Model Scoreboard\n\n")
        f.write(f"*Last Updated (UTC): `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}` | Version: `{state['equation_version']}`*\n\n")
        f.write("## Active Universal Constants (Zero Per-Object Tuning)\n")
        f.write("| Parameter | Current Value | Role |\n| :--- | :---: | :--- |\n")
        f.write(f"| `g_dag_ms2` | `{state['g_dag_ms2']:.5e}` m/s² | Universal galactic echo acceleration scale |\n")
        f.write(f"| `g_screen_ms2` | `{state['g_screen_ms2']:.4e}` m/s² | Strong-gravity screening cutoff |\n")
        f.write(f"| `kappa` / `beta` | `{state['kappa']}` / `{state['beta']}` | 3D cored-sphere geometry constants |\n")
        f.write(f"| `y_disk_spiral` / `y_etg_spheroid` | `{state['y_disk_spiral']}` / `{state['y_etg_spheroid']}` | Stellar mass-to-light ratios |\n")
        f.write(f"| `cluster_scale_boost` (`R_macro_kpc`) | `{state.get('cluster_scale_boost', 1.0)}` (`{state.get('R_macro_kpc', 200.0)}` kpc) | Cluster-scale macroscopic coherence factor |\n\n")
        f.write("## Live Python Cross-Survey Verification\n")
        for k, v in scores.items():
            f.write(f"- **{k}**: `{v}`\n")
        f.write("\n## Accepted Self-Rectifications\n")
        for u in state.get("accepted_upgrades", []):
            f.write(f"- {u}\n")

def discover_next_catalog(tested_ids, state, cycle_index):
    regimes = ["ROTATION_CURVE", "GRAV_LENSING", "GALAXY_CLUSTER"]
    target_regime = regimes[cycle_index % len(regimes)]

    for item in SEED_CATALOGS:
        if item["id"] not in tested_ids and item.get("regime") == target_regime:
            return item
    for item in SEED_CATALOGS:
        if item["id"] not in tested_ids:
            return item

    rk = state.get("regime_keywords", DEFAULT_STATE["regime_keywords"])
    exhausted = set(state.get("exhausted_keywords", []))
    kw_list = [k for k in rk.get(target_regime, ["galaxy rotation curve"]) if k not in exhausted]
    if not kw_list:
        kw_list = list(rk.get(target_regime, ["galaxy rotation curve"]))

    for kw in kw_list:
        found_any_new = False
        for srv in ["vizier.cfa.harvard.edu", "vizier.idia.ac.za"]:
            try:
                v = Vizier(vizier_server=srv, timeout=25)
                found = v.find_catalogs(kw, max_catalogs=45)
                for cat_id, cat_info in found.items():
                    if cat_id not in tested_ids and cat_id.startswith(("J/", "VII/")):
                        found_any_new = True
                        desc = str(getattr(cat_info, "description", kw))[:42].replace(" ", "_")
                        return {
                            "id": cat_id,
                            "regime": target_regime,
                            "name": f"Auto_{desc}",
                            "preferred_mirror": srv,
                        }
            except Exception as e:
                print(f"Mirror search warning on {srv} for '{kw}': {e}")
        if not found_any_new and kw not in exhausted:
            state.setdefault("exhausted_keywords", []).append(kw)
    return None

def fetch_catalog_tables(cat_entry):
    cat_id = cat_entry["id"]
    servers = list(VIZIER_SERVERS)
    pref = cat_entry.get("preferred_mirror")
    if pref and pref in servers:
        servers.remove(pref)
        servers.insert(0, pref)

    last_err = "Empty table list across active mirrors"
    for srv in servers:
        try:
            print(f"Fetching {cat_id} [{cat_entry.get('regime', 'MULTI')}] via mirror [{srv}]...")
            v = Vizier(columns=["*"], row_limit=3000, vizier_server=srv, timeout=20)
            cats = v.get_catalogs(cat_id)
            if len(cats) > 0:
                out = [(tname, cats[tname].to_pandas()) for tname in cats.keys()]
                return out, srv
        except Exception as e:
            print(f"Mirror {srv} failed for {cat_id}: {str(e)[:140]}")
            last_err = e
    raise RuntimeError(f"Catalogue {cat_id} unavailable on active mirrors: {last_err}")

def build_python_digest(dfs):
    digest = []
    total_rows = 0
    for tname, df in dfs:
        total_rows += len(df)
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        stats_block = ""
        if num_cols:
            desc = df[num_cols[:16]].describe(percentiles=[0.1, 0.5, 0.9]).round(4)
            stats_block = "\nNumeric Summary (count/mean/std/min/10%/50%/90%/max):\n" + desc.to_string() + "\n"
        if len(df) > 30:
            idxs = np.linspace(0, len(df) - 1, 30, dtype=int)
            sample_rows = df.iloc[idxs].to_csv(index=False)
        else:
            sample_rows = df.to_csv(index=False)
        digest.append(
            f"### Table `{tname}` (rows={len(df)}, columns={list(df.columns)}){stats_block}\nRepresentative Sample CSV Rows (spanning full table):\n{sample_rows}"
        )
    return "\n\n".join(digest), total_rows

def parse_json_safely(raw_text):
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except Exception:
        m = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if m:
            return json.loads(m.group(0))
        raise

def call_model_cascade(api_key, user_prompt):
    client = genai.Client(api_key=api_key)
    last_err = None
    for model_id, think_lvl, max_toks in MODEL_CASCADE:
        for attempt in range(2):
            try:
                print(f"Calling {model_id} [thinking={think_lvl}, attempt={attempt+1}]...")
                cfg = types.GenerateContentConfig(
                    system_instruction=SYSTEM_PHYSICS_PROMPT,
                    thinking_config=types.ThinkingConfig(thinking_level=think_lvl),
                    max_output_tokens=max_toks,
                    response_mime_type="application/json",
                )
                resp = client.models.generate_content(
                    model=model_id,
                    contents=user_prompt,
                    config=cfg,
                )
                if resp and resp.text:
                    return parse_json_safely(resp.text), f"{model_id} ({think_lvl})"
            except Exception as e:
                err_s = str(e)
                print(f"{model_id} returned: {err_s[:260]}")
                last_err = e
                if any(k in err_s for k in ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED")):
                    time.sleep(12 * (attempt + 1))
                    continue
                break
    raise RuntimeError(f"All models temporarily unavailable: {last_err}")

def ensure_summary_table_compatible():
    """Auto-migrates legacy 7-column SUMMARY.md to clean 8-column Multi-Regime table without breaking Markdown."""
    if not os.path.exists(SUMMARY_PATH):
        with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
            f.write("# Screened 3D Cored-Sphere Echo — Multi-Regime Discovery Leaderboard\n\n")
            f.write("| Cycle | Regime | VizieR ID | Dataset | Rows | Model | Verdict | Key Takeaway |\n")
            f.write("| :---: | :---: | :--- | :--- | :---: | :--- | :---: | :--- |\n")
        return

    with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if any("| Cycle | VizieR ID | Dataset |" in ln for ln in lines):
        upgraded = []
        for ln in lines:
            if "| Cycle | VizieR ID | Dataset |" in ln:
                upgraded.append("| Cycle | Regime | VizieR ID | Dataset | Rows | Model | Verdict | Key Takeaway |\n")
            elif ln.strip().startswith("| :---: | :--- | :--- |"):
                upgraded.append("| :---: | :---: | :--- | :--- | :---: | :--- | :---: | :--- |\n")
            elif ln.strip().startswith("| #"):
                parts = ln.split("|")
                if len(parts) == 9:
                    parts.insert(2, " `ROTATION_CURVE` ")
                    upgraded.append("|".join(parts))
                else:
                    upgraded.append(ln)
            else:
                upgraded.append(ln)
        with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
            f.writelines(upgraded)

def append_master_summary(cycle_num, regime, cat_id, cat_name, model_used, rows, res_json):
    ensure_summary_table_compatible()
    verdict = str(res_json.get("verdict", "INSPECTED")).replace("|", "/")
    takeaway = str(res_json.get("one_line_takeaway", "")).replace("|", "/").replace("\n", " ")
    with open(SUMMARY_PATH, "a", encoding="utf-8") as f:
        f.write(f"| #{cycle_num} | `{regime}` | `{cat_id}` | {cat_name} | {rows} | `{model_used}` | **{verdict}** | {takeaway} |\n")

def run_single_cycle(api_key, burst_index):
    state = load_or_init_state()
    tested, max_cycle = load_history_meta()

    dfs = None
    target = None
    used_mirror = None
    for attempt_idx in range(9):
        cand = discover_next_catalog(tested, state, max_cycle + burst_index + attempt_idx)
        if not cand:
            print("No untested catalogues available.")
            return False
        try:
            dfs, used_mirror = fetch_catalog_tables(cand)
            target = cand
            break
        except Exception as fetch_err:
            with open(HISTORY_PATH, "a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                    "vizier_id": cand["id"],
                    "dataset": cand["name"],
                    "status": "SKIPPED_MIRROR_UNAVAILABLE",
                    "error": str(fetch_err)[:160],
                }) + "\n")
            tested.add(cand["id"])
            print(f"Skipped {cand['id']} (not on active mirrors); checking next immediately...")

    if dfs is None or target is None:
        print("Could not find an available catalogue in 9 tries.")
        return False

    regime = target.get("regime", "MULTI_REGIME")
    safe_id = target["id"].replace("/", "_").replace("+", "p")
    for tname, df in dfs:
        t_clean = tname.replace("/", "_").replace("+", "p")
        df.to_csv(f"data/{t_clean}.csv", index=False)

    digest_text, total_rows = build_python_digest(dfs)
    cycle_num = max_cycle + 1
    live_benchmarks = compute_saved_benchmarks(state)

    user_prompt = f"""
CURRENT EVOLVING EQUATION STATE (fed forward from Cycles 0..{max_cycle}):
{json.dumps({k: v for k, v in state.items() if k not in ('state_history', 'exhausted_keywords')}, indent=2)}

LIVE PYTHON BENCHMARK SCORES ON ARCHIVED DATASETS:
{json.dumps(live_benchmarks, indent=2)}

ACTIVE PHYSICAL REGIME BEING TESTED: {regime}
NEWLY CRAWLED VIZIER CATALOGUE: {target['id']} ({target['name']}) via mirror {used_mirror}

PYTHON NUMERICAL DIGEST & FULL-RANGE SAMPLE DATA:
{digest_text[:28000]}

Return ONLY valid JSON with these exact keys:
{{
  "columns_identified": "exact kinematic, lensing (Einstein radius / M_lens), cluster X-ray/sigma_v, or baryonic mass columns + units",
  "quantitative_assessment": "thorough multi-paragraph UK English physics critique testing our Screened 3D Cored-Sphere Echo model against this {regime} dataset, including CMB/Cassini consistency checks",
  "proposed_single_refinement": "exact mathematical/physical statement of the single candidate refinement or structural term (or why baseline holds)",
  "proposed_g_dag_ms2": {state['g_dag_ms2']},
  "proposed_g_screen_ms2": {state['g_screen_ms2']},
  "proposed_cluster_scale_boost": {state.get('cluster_scale_boost', 1.0)},
  "proposed_R_macro_kpc": {state.get('R_macro_kpc', 200.0)},
  "verdict": "HOLD_BASELINE or ACCEPT_CANDIDATE or CATALOG_METADATA_ONLY",
  "one_line_takeaway": "concise 15-word summary for SUMMARY.md leaderboard",
  "next_vizier_search_keyword": "fresh VizieR search query for {regime} data"
}}
"""
    res_json, model_used = call_model_cascade(api_key, user_prompt)

    cand_params = {
        "g_dag_ms2": float(res_json.get("proposed_g_dag_ms2", state["g_dag_ms2"])),
        "g_screen_ms2": float(res_json.get("proposed_g_screen_ms2", state["g_screen_ms2"])),
        "cluster_scale_boost": float(res_json.get("proposed_cluster_scale_boost", state.get("cluster_scale_boost", 1.0))),
        "R_macro_kpc": float(res_json.get("proposed_R_macro_kpc", state.get("R_macro_kpc", 200.0))),
    }
    gate_ok, gate_msg, cand_scores = evaluate_python_benchmark_gate(state, cand_params)

    if res_json.get("verdict") == "ACCEPT_CANDIDATE" and not gate_ok:
        res_json["verdict"] = f"REJECTED_GATE ({gate_msg[:55]})"

    new_kw = str(res_json.get("next_vizier_search_keyword", "")).strip()
    rk = state.setdefault("regime_keywords", json.loads(json.dumps(DEFAULT_STATE["regime_keywords"])))
    rk.setdefault(regime, [])
    if new_kw and new_kw not in rk[regime]:
        rk[regime].append(new_kw)

    if res_json.get("verdict") == "ACCEPT_CANDIDATE" and gate_ok:
        state["state_history"].append({
            "cycle": cycle_num,
            "g_dag_ms2": state["g_dag_ms2"],
            "g_screen_ms2": state["g_screen_ms2"],
            "cluster_scale_boost": state.get("cluster_scale_boost", 1.0),
            "R_macro_kpc": state.get("R_macro_kpc", 200.0),
        })
        state["g_dag_ms2"] = cand_params["g_dag_ms2"]
        state["g_screen_ms2"] = cand_params["g_screen_ms2"]
        state["cluster_scale_boost"] = cand_params["cluster_scale_boost"]
        state["R_macro_kpc"] = cand_params["R_macro_kpc"]
        state["last_benchmark_scores"] = cand_scores
        state["accepted_upgrades"].append(
            f"Cycle #{cycle_num} [{regime}] ({target['id']}): {res_json.get('proposed_single_refinement', '')[:140]}"
        )
        write_benchmark_scoreboard(state, cand_scores)
    else:
        state["last_benchmark_scores"] = live_benchmarks
        write_benchmark_scoreboard(state, live_benchmarks)

    save_state(state)

    report_path = f"history/report_cycle_{cycle_num}_{safe_id}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# Loop Cycle #{cycle_num} [{regime}]: {target['name']} (`{target['id']}`)\n")
        f.write(f"*Mirror: `{used_mirror}` | Model: `{model_used}` | Rows: `{total_rows}` | Benchmark Gate: `{gate_msg}`*\n\n")
        f.write(f"## 1. Columns & Units Identified\n{res_json.get('columns_identified', '')}\n\n")
        f.write(f"## 2. Multi-Regime Physics Assessment\n{res_json.get('quantitative_assessment', '')}\n\n")
        f.write(f"## 3. Single Refinement & Verdict (`{res_json.get('verdict')}`)\n")
        f.write(f"{res_json.get('proposed_single_refinement', '')}\n")

    append_master_summary(cycle_num, regime, target["id"], target["name"], model_used, total_rows, res_json)

    with open(HISTORY_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "cycle": cycle_num,
            "regime": regime,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "vizier_id": target["id"],
            "dataset": target["name"],
            "model": model_used,
            "rows": total_rows,
            "verdict": res_json.get("verdict"),
            "gate_ok": gate_ok,
            "report": report_path,
        }) + "\n")

    print(f"SUCCESS: Cycle #{cycle_num} [{regime}] completed via {model_used} -> {report_path}")
    return True

def main():
    os.environ.pop("GOOGLE_API_KEY", None)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("FATAL: GEMINI_API_KEY is empty in GitHub Secrets!")
        sys.exit(1)

    for i in range(CYCLES_PER_RUN):
        print(f"\n================ MULTI-REGIME BURST CYCLE {i+1} OF {CYCLES_PER_RUN} ================")
        try:
            cont = run_single_cycle(api_key, i)
            if not cont:
                break
        except Exception as e:
            print(f"Burst cycle {i+1} stopped (all earlier cycles in this burst are safely saved!): {e}")
            if i == 0:
                sys.exit(1)
            break
        if i < CYCLES_PER_RUN - 1:
            time.sleep(12)

if __name__ == "__main__":
    main()
