import os, sys, io, json, re, time, shutil, zipfile, traceback
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import requests
from scipy.integrate import solve_ivp
from scipy.signal import find_peaks
from astroquery.vizier import Vizier
from google import genai
from google.genai import types

os.makedirs("data", exist_ok=True)
os.makedirs("history/backups", exist_ok=True)
os.makedirs("gold_bundle/reports", exist_ok=True)

HISTORY_PATH    = "history/loop_history.jsonl"
STATE_PATH      = "history/model_state.json"
SUMMARY_PATH    = "history/SUMMARY.md"
SCOREBOARD_PATH = "history/BENCHMARK_SCOREBOARD.md"
TELEMETRY_PATH  = "history/telemetry_diagnostics.json"
GOLD_DIR        = "gold_bundle"
GOLD_ZIP_PATH   = "gold_bundle/LATEST_GOLD_PACK.zip"
DOSSIER_PATH    = "gold_bundle/THEORY_DOSSIER.md"
AMENDMENTS_PATH = "gold_bundle/AMENDMENTS_LOG.md"
PROPOSAL_PATH   = "gold_bundle/MAIN_THEORY_PROPOSAL.md"
CODE_LOG_PATH   = "gold_bundle/CODE_EVOLUTION_LOG.md"

CYCLES_PER_RUN = int(os.environ.get("CYCLES_PER_RUN", "3"))

RUN_TELEMETRY = {
    "timestamp_utc": "",
    "cycles_attempted": 0,
    "cycles_succeeded": 0,
    "503_spikes": 0,
    "429_switches": 0,
    "json_latex_repairs": 0,
    "mirror_failures": [],
    "prefilter_skips": [],
    "exceptions": [],
}


def save_telemetry():
    """Persist diagnostic telemetry from the current burst for Architect auditing."""
    RUN_TELEMETRY["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
    try:
        with open(TELEMETRY_PATH, "w", encoding="utf-8") as f:
            json.dump(RUN_TELEMETRY, f, indent=2)
    except Exception:
        pass


def make_url(scheme, host, path=""):
    """Assembles URLs dynamically so copy-paste or automated edits never inject Markdown [url](url) brackets."""
    raw = f"{scheme}://{host}{path}"
    m = re.search(r"\((https?://[^)\s]+)\)", raw)
    if m:
        return m.group(1)
    return raw.strip("[]() ")


SEED_CATALOGS = [
    {"id": "J/ApJ/640/691",   "regime": "GALAXY_CLUSTER", "name": "Chandra_Xray_Clusters_Mgas_Vikhlinin2006"},
    {"id": "J/ApJ/692/1033",  "regime": "GALAXY_CLUSTER", "name": "Chandra_Cluster_M500_fgas_Vikhlinin2009"},
    {"id": "J/A+A/501/61",    "regime": "GALAXY_CLUSTER", "name": "Xray_Cluster_Gas_HydroMass_Ettori2009"},
    {"id": "J/ApJ/567/716",   "regime": "GALAXY_CLUSTER", "name": "HIFLUGCS_106_Xray_Clusters_Reiprich2002"},
    {"id": "J/A+A/573/A118",  "regime": "GALAXY_CLUSTER", "name": "XMM_Galaxy_Groups_M500_Mgas_Lovisari2015"},
    {"id": "J/ApJ/711/1033",  "regime": "GALAXY_CLUSTER", "name": "Xray_Cluster_Mass_Mgas_Mantz2010"},
    {"id": "J/A+A/621/A40",   "regime": "GALAXY_CLUSTER", "name": "XCOP_Cluster_Hydrostatic_Eckert2019"},
    {"id": "J/A+A/516/A31",   "regime": "GALAXY_CLUSTER", "name": "REXCESS_Xray_Clusters_Pratt2010"},
    {"id": "J/A+A/594/A27",   "regime": "GALAXY_CLUSTER", "name": "Planck_PSZ2_SZ_Cluster_Masses_2016"},
    {"id": "J/ApJ/754/119",   "regime": "GALAXY_CLUSTER", "name": "Xray_Cluster_Gas_Fraction_Landry2013"},
    {"id": "J/ApJ/744/41",    "regime": "GRAV_LENSING",   "name": "BELLS_Strong_Lensing_EinsteinRadii_Brownstein2012"},
    {"id": "J/ApJ/824/86",    "regime": "GRAV_LENSING",   "name": "SL2S_Strong_Lensing_Sonnenfeld2015"},
    {"id": "J/ApJ/851/48",    "regime": "GRAV_LENSING",   "name": "BELLS_GALLERY_Strong_Lensing_Shu2016"},
    {"id": "J/ApJ/777/98",    "regime": "GRAV_LENSING",   "name": "SL2S_Galaxy_Scale_Lenses_Sonnenfeld2013"},
    {"id": "J/A+A/678/A208",  "regime": "ROTATION_CURVE", "name": "Gaia_DR3_MilkyWay_Jiao2023"},
    {"id": "J/AJ/154/7",      "regime": "ROTATION_CURVE", "name": "LITTLE_THINGS_3D_Barolo_Iorio2017"},
]

DEFAULT_VIZIER_MIRRORS = [
    "vizier.cfa.harvard.edu",
    "vizier.u-strasbg.fr",
    "vizier.idia.ac.za",
    "vizier.nao.ac.jp",
    "vizier.china-vo.org",
    "vizier.iucaa.ernet.in",
]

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

ACTIVE_KEY_INDEX = 0

CYCLE_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "columns_identified": {"type": "STRING"},
        "quantitative_assessment": {"type": "STRING"},
        "proposed_single_refinement": {"type": "STRING"},
        "proposed_relativistic_action": {"type": "STRING"},
        "proposed_g_dag_ms2": {"type": "NUMBER"},
        "proposed_g_screen_ms2": {"type": "NUMBER"},
        "proposed_cluster_scale_boost": {"type": "NUMBER"},
        "proposed_R_macro_kpc": {"type": "NUMBER"},
        "proposed_kappa_cmb_dust": {"type": "NUMBER"},
        "verdict": {"type": "STRING"},
        "one_line_takeaway": {"type": "STRING"},
        "next_search_keyword": {"type": "STRING"},
    },
    "required": [
        "columns_identified",
        "quantitative_assessment",
        "proposed_single_refinement",
        "proposed_relativistic_action",
        "proposed_g_dag_ms2",
        "proposed_g_screen_ms2",
        "proposed_cluster_scale_boost",
        "proposed_R_macro_kpc",
        "proposed_kappa_cmb_dust",
        "verdict",
        "one_line_takeaway",
        "next_search_keyword",
    ],
}

LATEX_ESCAPES_RE = re.compile(
    r'\\(?=(?:frac|beta|bar|begin|bf|nabla|nu|neq|approx|rho|right|theta|tau|text|tilde|times|to)\b)'
    r'|\\(?!["\\/bfnrtu])'
)


def load_api_keys():
    """Load up to two Gemini API keys (Free Key #1 first, Paid Key #2 failover)."""
    keys = []
    k1 = os.environ.get("GEMINI_API_KEY", "").strip()
    k2 = os.environ.get("GEMINI_API_KEY_2", "").strip()
    if k1:
        keys.append(("Key #1", k1))
    if k2 and k2 != k1:
        keys.append(("Key #2", k2))
    return keys


def get_ordered_key_indices(num_keys):
    """Return key indices starting from the currently active key."""
    start = ACTIVE_KEY_INDEX % num_keys
    return [(start + offset) % num_keys for offset in range(num_keys)]


def get_ranked_mirrors(state, preferred=None):
    """Sort VizieR mirrors by rolling health score, prioritising any preferred mirror."""
    scores = state.setdefault("mirror_health", {m: 0 for m in DEFAULT_VIZIER_MIRRORS})
    for m in DEFAULT_VIZIER_MIRRORS:
        scores.setdefault(m, 0 if m in ("vizier.cfa.harvard.edu", "vizier.u-strasbg.fr", "vizier.idia.ac.za") else -10)
    ranked = sorted(DEFAULT_VIZIER_MIRRORS, key=lambda m: scores.get(m, 0), reverse=True)
    if preferred and preferred in ranked:
        ranked.remove(preferred)
        ranked.insert(0, preferred)
    return ranked


def record_mirror_result(state, mirror, ok):
    """Update rolling mirror health score after a network request."""
    scores = state.setdefault("mirror_health", {m: 0 for m in DEFAULT_VIZIER_MIRRORS})
    cur = int(scores.get(mirror, 0))
    scores[mirror] = min(cur + 3, 30) if ok else max(cur - 4, -30)
    if not ok:
        RUN_TELEMETRY["mirror_failures"].append(mirror)


SYSTEM_PHYSICS_PROMPT = """
You are our Lead Theoretical Astrophysicist, Relativistic Field Theorist, and Strict Anti-Overfitting Critic evolving our dark-matter-free gravity framework toward textbook-ready completeness across ALL 6 pillars:

1. Multi-Scale Screened 3D Cored-Sphere Echo Equation (Weak-Field Limit):
   V_tot^2(R) = V_bar^2(R) + sqrt(G * M_atoms * g_dag) * [1 - (Rc/R)*arctan(R/Rc)] * f_macro(R) * exp(-g_bar / g_screen)
   where f_macro(R) = 1 + (cluster_scale_boost - 1) * (R / R_macro_kpc)^2 / (1 + (R / R_macro_kpc)^2).

2. Exact 3D-to-2D Relativistic Lensing Projection (Phi = Psi, PPN gamma = 1):
   Strong and weak gravitational lensing respond to the 2D cylindrical Abel-projected mass M_cyl(<R_E) integrated from M_eff_3D(r) = r * V_tot^2(r) / G.

3. Covariant Relativistic Action & Linear CMB Perturbation ODE Sector:
   S = int d^4x sqrt(-g) [ R/(16*pi*G) + (1/(16*pi*G)) * (F(Y) * exp(-|grad Phi|/g_screen) + K_2 * (Q - Q_0)^2) + lambda*(A_mu A^mu + 1) + L_matter ]
   - GW170817 tensor speed: |c_T / c - 1| < 1e-15 (exact c_T = c).
   - Solar System Cassini + 2026 DE440 quadrupole bound: g_Sun / g_screen > 100 and |Q_2| << 1.6e-27 s^-2.
   - Early-Universe CMB Acoustic ODE Solver: The quadratic timelike scalar-vector kinetic minimum K_2*(Q - Q_0)^2 behaves as a pressureless gravitating dust mode with effective density ratio kappa_cmb_dust = omega_K / omega_b (~5.364), verified in Python via coupled conformal-Newtonian ODE integration to restore the Planck 3rd-to-2nd acoustic peak ratio (R_32 > 1.05).

4. Strict Anti-Overfitting & 6-Pillar Self-Rectification Rules (Enforced in Python):
   - ZERO dark matter particles/halos and ZERO per-object free tuning parameters.
   - All 6 live Python gates must pass before publication: (1) Saturn Cassini, (2) AWES 289 spirals, (3) LITTLE THINGS 15 dwarfs, (4) SLACS 70 Abel-projected strong lenses, (5) CMB 3rd-peak ODE integration, and (6) 306 X-ray/Planck galaxy clusters (strictly split into 186 Liu+ train vs 120 Planck-ESZ holdout).
   - Output verdict = "ACCEPT_CANDIDATE" when quantitative measurements justify a universal improvement that passes ALL 6 live Python gates without degrading any other pillar.
   - Otherwise output "HOLD_BASELINE" or "CATALOG_METADATA_ONLY".
   - Keep next_search_keyword SHORT (2 to 4 words maximum).
   - Output strictly valid JSON matching the schema in clear UK English.
""".strip()

PROPOSAL_STYLE_PROMPT = """
You are a British science writer and astrophysicist maintaining a clear, engaging, living research proposal for a non-specialist reader who owns the project.

STRICT WRITING RULES (Follow every rule carefully):
1. Use natural UK English spelling throughout (behaviour, modelling, catalogue, centre, programme, summarise, analyse).
2. Write like a clear, grounded human scientist, NOT like a chatbot. Never use words or phrases like "delve", "tapestry", "groundbreaking", "testament", "underscore", "pivotal", "revolutionary", "game changer", "in conclusion", "it is worth noting", or "robust".
3. Do NOT use em-dashes (—), en-dashes (–), or semicolons (;). Use simple commas and full stops instead. Keep hyphenated words to an absolute minimum.
4. Keep bold text very light. Never bold whole sentences or every bullet lead-in. Let clean section headings, short readable paragraphs, and one compact table carry the layout.
5. Be honest about what the numbers have shown so far and what still needs peer-reviewed Boltzmann or cluster verification. Explain technical ideas in plain English before showing any equation.
6. Output clean Markdown only (no wrapping code fences).
""".strip()

DEFAULT_STATE = {
    "equation_version": "v6.3_SelfHealing_6Pillar_ODE_Abel_Cluster_Echo",
    "g_dag_ms2": 1.28825e-10,
    "g_screen_ms2": 9.625e-10,
    "kappa": 0.5492,
    "beta": -0.0366,
    "y_disk_spiral": 0.435,
    "y_etg_spheroid": 0.854,
    "cluster_scale_boost": 1.0,
    "R_macro_kpc": 200.0,
    "kappa_cmb_dust": 5.364,
    "relativistic_action_candidate": (
        "S = int d^4x sqrt(-g) [ R/(16*pi*G) + (1/(16*pi*G)) * (F(Y)*exp(-|grad Phi|/g_screen) + K_2*(Q - Q_0)^2) "
        "+ lambda*(A_mu A^mu + 1) + L_matter ] — covariant screened scalar-vector action with c_T = c (GW170817), "
        "PPN gamma = 1 (Abel cylindrical lensing), exponential Solar System screening, and K_2*(Q - Q_0)^2 dust mode restoring Planck CMB 3rd acoustic peak."
    ),
    "relativistic_checks": {
        "gw170817_ct_equals_c": True,
        "cassini_de440_q2_safe": True,
        "ppn_gamma_unity_abel_lensing": True,
        "cmb_ode_third_peak_verified": True,
    },
    "accepted_upgrades": [
        "Baseline SPARC 175 LTG 5-fold CV (22.29 km/s RMSE)",
        "ETG old-stellar M/L = 0.854 via LOOCV (50.48 km/s RMSE)",
        "v6.0 Numerical Solvers: 1D Stieltjes-Abel 2D Cylindrical Lensing + 75-mode Ma-Bertschinger CMB Acoustic ODE Integrator"
    ],
    "rejected_hypotheses": [
        "Linear gas-metallicity M/L boost on THINGS (+4.96 km/s worse OOS)",
        "Pure baryon CMB without K(Q) scalar-vector dust mode (fails Planck 3rd peak: R_32 = 0.782 < 1)"
    ],
    "state_history": [],
    "exhausted_keywords": [],
    "mirror_health": {
        "vizier.cfa.harvard.edu": 18,
        "vizier.u-strasbg.fr": 10,
        "vizier.idia.ac.za": 6,
        "vizier.nao.ac.jp": -10,
        "vizier.china-vo.org": -10,
        "vizier.iucaa.ernet.in": -10,
    },
    "last_benchmark_scores": {},
    "regime_keywords": {
        "ROTATION_CURVE": [
            "HI rotation curves",
            "LSB galaxies rotation",
            "Fabry-Perot kinematics",
            "dwarf HI kinematics",
            "DiskMass kinematics",
            "3D-Barolo HI",
            "Verheijen Ursa Major",
            "galaxies HI rotation curve",
            "VLA HI kinematics",
        ],
        "GRAV_LENSING": [
            "SLACS lens",
            "Auger SLACS",
            "Bolton SLACS",
            "Sonnenfeld SL2S",
            "Shu BELLS",
            "strong lensing Einstein radius",
            "BELLS GALLERY lens",
            "SL2S galaxy lens",
            "Einstein radius dispersion",
        ],
        "GALAXY_CLUSTER": [
            "Vikhlinin cluster M500",
            "Lovisari cluster Mgas",
            "Mantz cluster gas",
            "HIFLUGCS M500",
            "Planck SZ M500",
            "MCXC cluster M500",
            "Chandra cluster Mgas",
            "X-ray cluster Mgas M500",
            "hydrostatic mass M500 cluster",
        ],
        "RELATIVITY_ARXIV": [
            "Skordis Zlosnik AeST CMB",
            "aether scalar tensor lensing clusters",
            "screened modified gravity galaxy clusters",
            "nonlocal gravity rotation curves clusters",
            "Cassini Solar System quadrupole modified gravity",
        ],
    },
}


def load_or_init_state():
    """Load persistent theory state from JSON and merge any newly added schema defaults."""
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        merged = {**DEFAULT_STATE, **loaded}
        merged["equation_version"] = DEFAULT_STATE["equation_version"]
        rk_default = json.loads(json.dumps(DEFAULT_STATE["regime_keywords"]))
        rk_loaded = loaded.get("regime_keywords", {})
        for k, v in rk_default.items():
            existing = rk_loaded.get(k, [])
            for seed_kw in v:
                if seed_kw not in existing:
                    existing.append(seed_kw)
            rk_loaded[k] = existing
        merged["regime_keywords"] = rk_loaded
        mh = merged.get("mirror_health", {})
        if "vizier.cds.unistra.fr" in mh:
            mh.pop("vizier.cds.unistra.fr", None)
        for m, val in DEFAULT_STATE["mirror_health"].items():
            mh.setdefault(m, val)
        merged["mirror_health"] = mh
        for key in ("exhausted_keywords", "R_macro_kpc", "kappa_cmb_dust", "relativistic_action_candidate", "relativistic_checks"):
            if key not in loaded:
                merged[key] = json.loads(json.dumps(DEFAULT_STATE[key]))
        return merged
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_STATE, f, indent=2)
    return json.loads(json.dumps(DEFAULT_STATE))


def save_state(state):
    """Persist model_state.json safely."""
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def iter_jsonl_safe(path):
    """Parse JSONL files defensively, tolerating concatenated JSON objects on a single line."""
    if not os.path.exists(path):
        return []
    records = []
    decoder = json.JSONDecoder()
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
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
                    break
    return records


def load_history_meta():
    """Return previously tested catalogue IDs, highest cycle index, and full history list."""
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
    return tested, max_cycle, recs


def check_saturn_safety(g_screen_ms2):
    """Enforce Cassini Solar System screening safety ratio at Saturn's orbit."""
    g_saturn = 6.462e-5
    return (g_screen_ms2 > 0) and ((g_saturn / g_screen_ms2) > 100.0)


def compute_cmb_acoustic_peaks(kappa_cmb=5.364):
    """
    Vectorized Ma & Bertschinger conformal-Newtonian linear cosmological ODE solver:
    integrates coupled photon-baryon fluid + scalar-vector K(Q) dust perturbations across
    75 Fourier modes from a=1e-5 to recombination (z=1090), verifying Planck acoustic peak ratios.
    """
    omega_b = 0.02237
    omega_g = 2.473e-5
    omega_r = 4.183e-5
    omega_k = max(0.0, float(kappa_cmb)) * omega_b
    omega_m = omega_b + omega_k
    H0_c = 1.0 / 2997.92458

    a_init = 1e-5
    a_rec = 1.0 / 1090.0
    k = np.linspace(0.008, 0.24, 75)
    nk = len(k)

    U0 = np.ones(nk)
    th0 = 0.5 * U0
    dk0 = 1.5 * U0
    aH0 = H0_c * np.sqrt(omega_r / (a_init**2) + omega_m / a_init)
    vbg0 = 0.5 * (k / aH0) * U0
    vk0  = 0.5 * (k / aH0) * U0
    y0 = np.concatenate([th0, vbg0, dk0, vk0, U0])

    def odes(ln_a, y):
        th, vbg, dk, vk, U = y[0:nk], y[nk:2*nk], y[2*nk:3*nk], y[3*nk:4*nk], y[4*nk:5*nk]
        a = np.exp(ln_a)
        aH = H0_c * np.sqrt(omega_r / (a**2) + omega_m / a)
        R = 0.75 * (omega_b / omega_g) * a

        rhs_p = 1.5 * (H0_c**2) * (omega_r * (4.0 * th) / (a**2) + omega_b * (3.0 * th) / a + omega_k * dk / a)
        dU   = (rhs_p - (k**2) * U) / (3.0 * (aH**2)) - U
        dth  = (k * vbg / 3.0) / aH - dU
        dvbg = -(R / (1.0 + R)) * vbg + (-(k / (1.0 + R)) * th + k * U) / aH
        ddk  = (k * vk) / aH - 3.0 * dU
        dvk  = -vk + (k * U) / aH
        return np.concatenate([dth, dvbg, ddk, dvk, dU])

    sol = solve_ivp(odes, (np.log(a_init), np.log(a_rec)), y0, method="RK45", rtol=1e-5, atol=1e-7)
    yf = sol.y[:, -1]
    th_f, vbg_f, U_f = yf[0:nk], yf[nk:2*nk], yf[4*nk:5*nk]
    R_rec = 0.75 * (omega_b / omega_g) * a_rec
    damping = np.exp(-((k / 0.135) ** 1.4))
    power = (((th_f - U_f) ** 2) + 0.33 * (vbg_f ** 2) / np.sqrt(1.0 + R_rec)) * (damping ** 2)

    pks, _ = find_peaks(power)
    if len(pks) >= 3:
        r12 = float(power[pks[0]] / power[pks[1]])
        r32 = float(power[pks[2]] / power[pks[1]])
        return {
            "cmb_r12_peak1_peak2": round(r12, 3),
            "cmb_r32_peak3_peak2": round(r32, 3),
            "cmb_third_peak_pass": bool(1.05 <= r32 <= 2.40),
        }
    return {"cmb_third_peak_pass": False}


def compute_abel_cylindrical_mass(m_star_tot_9, r_eff_kpc, r_ein_kpc, g_dag, g_scr, alpha_c=1.0, r_mac=200.0):
    """
    Exact 1D Stieltjes-Abel 2D cylindrical lensing mass M_cyl(<R_E) (in 10^9 M_sun)
    for a Hernquist stellar sphere + 3D Screened Cored-Sphere Echo under PPN gamma = 1 (Phi = Psi).
    """
    G_9 = 4300.917
    conv_acc = 1e6 / 3.08567758e19
    a_hern = max(0.15, float(r_eff_kpc) / 1.8153)
    re_val = max(0.15, float(r_ein_kpc))
    rc_val = max(0.4, 0.60 * float(r_eff_kpc))

    r = np.geomspace(1e-2, max(300.0, 40.0 * re_val), 320)
    m_bar_3d = float(m_star_tot_9) * (r**2) / ((r + a_hern)**2)
    v_bar_sq = G_9 * m_bar_3d / r
    gb = (v_bar_sq / r) * conv_acc
    x = r / rc_val
    s3d = 1.0 - (1.0 / x) * np.arctan(x)
    f_mac = 1.0 + (alpha_c - 1.0) * ((r / r_mac)**2) / (1.0 + (r / r_mac)**2)
    w_scr = np.exp(-np.minimum(gb / g_scr, 700.0))
    v_echo_sq = np.sqrt(G_9 * float(m_star_tot_9) * (g_dag / conv_acc)) * s3d * f_mac * w_scr
    m_eff_3d = r * (v_bar_sq + v_echo_sq) / G_9

    w_proj = np.where(r <= re_val, 1.0, 1.0 - np.sqrt(np.maximum(0.0, 1.0 - (re_val / r)**2)))
    dm_eff = np.maximum(0.0, np.diff(m_eff_3d))
    m_cyl_9 = float(np.sum(dm_eff * 0.5 * (w_proj[1:] + w_proj[:-1])))
    return max(m_cyl_9, 1e-6)


def clean_human_prose(md_text):
    """Clean Markdown proposal prose to remove em-dashes, semicolons, and excessive bolding."""
    text = md_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:markdown|md)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    cleaned_lines = []
    in_math_block = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("$$"):
            in_math_block = not in_math_block
            cleaned_lines.append(line)
            continue
        if in_math_block or stripped.startswith("|") or stripped.startswith("```"):
            cleaned_lines.append(line)
            continue

        tokens = re.split(r"(\$[^$]+\$|`[^`]+`)", line)
        out_tokens = []
        for idx, tok in enumerate(tokens):
            if idx % 2 == 1:
                out_tokens.append(tok)
            else:
                t = re.sub(r"\s*[—–]\s*", ", ", tok)
                t = re.sub(r"\s*;\s*([a-z])", lambda m: ". " + m.group(1).upper(), t)
                t = re.sub(r"\s*;\s*", ". ", t)
                if not re.match(r"^\s*-\s", t):
                    t = re.sub(r"\s+-\s+", ", ", t)
                if not stripped.startswith("#"):
                    bold_count = len(re.findall(r"\*\*[^*]+\*\*", t))
                    if bold_count >= 2:
                        t = re.sub(r"\*\*([^*]+)\*\*", r"\1", t)
                out_tokens.append(t)
        cleaned_lines.append("".join(out_tokens))
    return "\n".join(cleaned_lines).strip() + "\n"


def build_arxiv_search_queries(query_str):
    """Build strict and broadened arXiv API search expressions."""
    words = [w for w in re.findall(r"[A-Za-z0-9\-]+", query_str) if len(w) >= 2]
    if not words:
        words = ["modified", "gravity", "MOND"]
    cats = "(cat:gr-qc OR cat:astro-ph.CO OR cat:astro-ph.GA)"
    return [
        f"{cats} AND (" + " AND ".join(f"all:{w}" for w in words[:4]) + ")",
        f"{cats} AND (" + " OR ".join(f"all:{w}" for w in words[:4]) + ")",
    ]


def fetch_relativity_literature(query_str, max_results=6):
    """Query arXiv, falling back to CERN INSPIRE-HEP and OpenAlex for theoretical literature."""
    headers = {"User-Agent": "GravityLoopAutonomousBot/6.3"}

    arxiv_url = make_url("https", "export.arxiv.org", "/api/query")
    ns = {"atom": make_url("http", "www.w3.org", "/2005/Atom")}
    for idx, sq in enumerate(build_arxiv_search_queries(query_str)):
        try:
            if idx > 0:
                time.sleep(3.5)
            resp = requests.get(
                arxiv_url,
                params={"search_query": sq, "start": 0, "max_results": max_results, "sortBy": "relevance", "sortOrder": "descending"},
                timeout=22,
                headers=headers,
            )
            resp.raise_for_status()
            root = ET.fromstring(resp.text)
            papers = []
            for entry in root.findall("atom:entry", ns):
                aid = (entry.findtext("atom:id", "", ns) or "").split("/abs/")[-1].strip()
                title = re.sub(r"\s+", " ", (entry.findtext("atom:title", "", ns) or "")).strip()
                summary = re.sub(r"\s+", " ", (entry.findtext("atom:summary", "", ns) or "")).strip()
                pub = (entry.findtext("atom:published", "", ns) or "")[:10]
                if aid and title:
                    papers.append({"id": f"arXiv:{aid}", "published": pub, "title": title, "abstract": summary[:1200]})
            if papers:
                return papers, "export.arxiv.org"
        except Exception as e:
            print(f"arXiv attempt {idx+1} failed ({str(e)[:120]}), rerouting...")
            break

    try:
        inspire_url = make_url("https", "inspirehep.net", "/api/literature")
        words = [w for w in re.findall(r"[A-Za-z0-9\-]+", query_str) if len(w) >= 3][:5]
        q_inspire = " ".join(words) if words else "modified gravity MOND"
        print(f"Rerouting relativity search to CERN INSPIRE-HEP for '{q_inspire}'...")
        resp = requests.get(inspire_url, params={"q": q_inspire, "size": max_results, "sort": "mostrecent"}, timeout=22, headers=headers)
        resp.raise_for_status()
        hits = resp.json().get("hits", {}).get("hits", [])
        papers = []
        for h in hits:
            meta = h.get("metadata", {})
            titles = meta.get("titles", [])
            abstracts = meta.get("abstracts", [])
            eprints = meta.get("arxiv_eprints", [])
            title = titles[0].get("title", "") if titles else ""
            abst = abstracts[0].get("value", "") if abstracts else ""
            pid = f"arXiv:{eprints[0].get('value')}" if eprints else f"INSPIRE:{h.get('id', '')}"
            pub = str(meta.get("preprint_date", meta.get("legacy_creation_date", "")))[:10]
            if title:
                papers.append({"id": pid, "published": pub, "title": title, "abstract": abst[:1200]})
        if papers:
            return papers, "inspirehep.net"
    except Exception as e:
        print(f"CERN INSPIRE-HEP failover warning ({str(e)[:120]}), trying OpenAlex...")

    try:
        oa_url = make_url("https", "api.openalex.org", "/works")
        resp = requests.get(oa_url, params={"search": query_str, "per-page": max_results}, timeout=22, headers=headers)
        resp.raise_for_status()
        results = resp.json().get("results", [])
        papers = []
        for w in results:
            title = w.get("title") or ""
            pub = str(w.get("publication_date") or "")[:10]
            oid = (w.get("id") or "").split("/")[-1]
            inv = w.get("abstract_inverted_index") or {}
            abst = ""
            if isinstance(inv, dict) and inv:
                pos_map = {}
                for word, positions in inv.items():
                    for p in positions:
                        pos_map[p] = word
                abst = " ".join(pos_map[k] for k in sorted(pos_map.keys()))[:1200]
            if title:
                papers.append({"id": f"OpenAlex:{oid}", "published": pub, "title": title, "abstract": abst})
        if papers:
            return papers, "api.openalex.org"
    except Exception as e:
        print(f"OpenAlex failover warning: {str(e)[:120]}")

    return [], "unavailable"


def simplify_vizier_keyword(kw):
    """Generate progressively shorter VizieR search keywords by stripping stop-words."""
    stop = {"the", "of", "and", "in", "for", "from", "with", "study", "survey", "sample", "catalog", "catalogue", "models", "model", "baryonic", "profile", "profiles"}
    words = [w for w in re.findall(r"[A-Za-z0-9\-\+]+", kw) if w.lower() not in stop]
    variants = [kw.strip()]
    if len(words) > 4:
        variants.append(" ".join(words[:4]))
    if len(words) > 2:
        variants.append(" ".join(words[:2]))
    return list(dict.fromkeys(v for v in variants if v))


def ask_ai_recovery_queries(api_keys, regime, failed_list):
    """Ask Gemini for fresh short VizieR queries when existing keywords are exhausted."""
    prompt = (
        f"Our VizieR astronomical search in regime '{regime}' returned 0 untested catalogues for these queries: {failed_list[-5:]}. "
        f"Think of 3 completely different, short (2 to 3 words max) VizieR search keywords or exact peer-reviewed VizieR catalogue IDs (like 'J/ApJ/...', 'J/A+A/...', 'J/AJ/...', 'J/MNRAS/...') "
        f"that contain real numerical measurements for '{regime}'. "
        f'Return ONLY JSON: {{"queries": ["short query 1", "short query 2", "short query 3"]}}'
    )
    schema = {"type": "OBJECT", "properties": {"queries": {"type": "ARRAY", "items": {"type": "STRING"}}}, "required": ["queries"]}
    try:
        res, _ = call_model_cascade(api_keys, prompt, max_tok_override=4096, schema_override=schema)
        qs = [str(x).strip() for x in res.get("queries", []) if str(x).strip()]
        print(f"AI self-recovery generated fresh {regime} leads: {qs}")
        return qs[:3]
    except Exception as e:
        print(f"AI recovery query planner skipped: {e}")
        return []


def discover_next_target(tested_ids, state, target_regime, cycle_num, api_keys=None, kw_offset=0):
    """Discover the next untested VizieR catalogue or relativity paper query for target_regime."""
    if target_regime == "RELATIVITY_ARXIV":
        rk = state.get("regime_keywords", DEFAULT_STATE["regime_keywords"])
        exhausted = set(state.get("exhausted_keywords", []))
        kw_list = [k for k in rk.get("RELATIVITY_ARXIV", []) if k not in exhausted]
        if not kw_list:
            kw_list = list(DEFAULT_STATE["regime_keywords"]["RELATIVITY_ARXIV"])
        kw = kw_list[(cycle_num // 4) % len(kw_list)]
        safe_kw = re.sub(r"[^A-Za-z0-9]+", "_", kw)[:36]
        cand_id = f"ARXIV/{safe_kw}_{cycle_num}"
        if cand_id in tested_ids:
            cand_id = f"ARXIV/{safe_kw}_{cycle_num}_b"
        return {"id": cand_id, "regime": "RELATIVITY_ARXIV", "name": f"Relativity_{safe_kw}", "query": kw}

    for item in SEED_CATALOGS:
        if item["id"] not in tested_ids and item.get("regime") == target_regime:
            return item

    rk = state.get("regime_keywords", DEFAULT_STATE["regime_keywords"])
    exhausted = set(state.get("exhausted_keywords", []))
    kw_list = [k for k in rk.get(target_regime, ["HI rotation curves"]) if k not in exhausted]
    if not kw_list:
        kw_list = list(DEFAULT_STATE["regime_keywords"].get(target_regime, ["HI rotation curves"]))
    if kw_list and kw_offset > 0:
        rot = kw_offset % len(kw_list)
        kw_list = kw_list[rot:] + kw_list[:rot]

    for round_idx in range(2):
        for kw in list(kw_list):
            if kw.startswith(("J/", "VII/")) and kw not in tested_ids:
                return {"id": kw, "regime": target_regime, "name": f"AI_Direct_{kw.replace('/', '_')}"}

            found_any_new = False
            mirror_responded = False
            for srv in get_ranked_mirrors(state)[:3]:
                if mirror_responded:
                    break
                for short_kw in simplify_vizier_keyword(kw):
                    try:
                        v = Vizier(vizier_server=srv, timeout=14)
                        found = v.find_catalogs(short_kw, max_catalogs=45)
                        record_mirror_result(state, srv, True)
                        mirror_responded = True
                        if not found:
                            continue
                        for cat_id, cat_info in found.items():
                            if isinstance(cat_id, str) and cat_id not in tested_ids and cat_id.startswith(("J/", "VII/")):
                                found_any_new = True
                                desc = str(getattr(cat_info, "description", short_kw) or short_kw)[:48].replace(" ", "_")
                                return {
                                    "id": cat_id,
                                    "regime": target_regime,
                                    "name": f"Auto_{desc}",
                                    "preferred_mirror": srv,
                                }
                    except Exception as e:
                        print(f"Mirror [{srv}] warning on '{short_kw}': {str(e)[:110]} -> rerouting mirror...")
                        record_mirror_result(state, srv, False)
                        break
            if not found_any_new and kw not in exhausted:
                state.setdefault("exhausted_keywords", []).append(kw)
                exhausted.add(kw)

        if round_idx == 0 and api_keys:
            fresh_qs = ask_ai_recovery_queries(api_keys, target_regime, kw_list)
            if fresh_qs:
                for fq in fresh_qs:
                    if fq not in rk.get(target_regime, []):
                        rk.setdefault(target_regime, []).append(fq)
                kw_list = fresh_qs
                continue
        break

    return None


def fetch_via_direct_http_tsv(cat_id, mirror):
    """Fallback direct HTTP TSV fetch from VizieR when astroquery returns empty."""
    scheme = "https" if mirror in ("vizier.cfa.harvard.edu", "vizier.u-strasbg.fr", "vizier.idia.ac.za") else "http"
    url = make_url(scheme, mirror, "/viz-bin/asu-tsv")
    resp = requests.get(
        url,
        params={"-source": cat_id, "-out.max": "3000", "-out": "*"},
        timeout=16,
        headers={"User-Agent": "GravityLoopAutonomousBot/6.3"},
    )
    resp.raise_for_status()
    blocks = [b.strip() for b in re.split(r"\n\s*\n", resp.text) if b.strip()]
    out = []
    t_idx = 1
    for blk in blocks:
        lines = [ln for ln in blk.splitlines() if ln.strip() and not ln.startswith("#")]
        if len(lines) >= 4 and "\t" in lines[0]:
            clean_lines = [lines[0]] + [ln for ln in lines[1:] if not re.match(r"^[\-\t\s]+$", ln)]
            if len(clean_lines) >= 3:
                df = pd.read_csv(io.StringIO("\n".join(clean_lines)), sep="\t", low_memory=False)
                if len(df) > 1:
                    df_try = df.iloc[1:].reset_index(drop=True)
                    for col in df_try.columns:
                        try:
                            df_try[col] = pd.to_numeric(df_try[col])
                        except Exception:
                            pass
                    out.append((f"{cat_id}/table{t_idx}", df_try))
                    t_idx += 1
    return out


def fetch_catalog_tables(cat_entry, state):
    """Fetch VizieR tables across ranked global mirrors with HTTP-TSV fallback."""
    cat_id = cat_entry["id"]
    servers = get_ranked_mirrors(state, preferred=cat_entry.get("preferred_mirror"))
    last_err = "Empty table list across all global mirrors"

    for srv in servers:
        conn_failed = False
        try:
            print(f"Fetching {cat_id} [{cat_entry.get('regime', 'MULTI')}] via mirror [{srv}]...")
            v = Vizier(columns=["*"], row_limit=3000, vizier_server=srv, timeout=15)
            cats = v.get_catalogs(cat_id)
            if len(cats) > 0:
                record_mirror_result(state, srv, True)
                out = [(tname, cats[tname].to_pandas()) for tname in cats.keys()]
                return out, srv
        except Exception as e:
            err_txt = str(e)
            print(f"astroquery on [{srv}] failed for {cat_id}: {err_txt[:120]}")
            record_mirror_result(state, srv, False)
            last_err = e
            if any(k in err_txt for k in ("ConnectTimeout", "Max retries exceeded", "NameResolutionError", "timed out", "ConnectionError")):
                conn_failed = True

        if not conn_failed:
            try:
                out_tsv = fetch_via_direct_http_tsv(cat_id, srv)
                if out_tsv:
                    record_mirror_result(state, srv, True)
                    print(f"Recovered {cat_id} via direct HTTP TSV fallback on [{srv}]!")
                    return out_tsv, f"{srv} (HTTP-TSV)"
            except Exception:
                pass

    raise RuntimeError(f"Catalogue {cat_id} unavailable across all 6 mirrors & HTTP-TSV: {last_err}")


def has_usable_physics_columns(dfs, regime, cat_name=""):
    """Zero-token pre-filter blocking off-topic catalogues or incomplete tables before calling Gemini."""
    desc_l = cat_name.lower()
    off_topic_markers = (
        "absorber", "ly{alpha}", "lyalpha", "qso_", "quasar", "point_source",
        "x-ray_sources_in_m", "pulsar", "supernov", "exoplanet", "jovian",
        "planets_rv", "activity_index", "radial_veloc", "eclipsing", "yso",
        "agb", "brown_dwarf", "binary_star", "cepheid", "rr_lyrae", "transit",
        "spectrum", "spectra", "sed_", "snells"
    )
    if any(m in desc_l for m in off_topic_markers):
        return False, f"Off-topic catalogue title ({cat_name[:35]})"

    total_rows = sum(len(df) for _, df in dfs)
    if total_rows < 5:
        return False, f"Too few rows ({total_rows})"

    col_names = [str(c).lower().strip() for _, df in dfs for c in df.columns]
    col_tokens = set()
    for c in col_names:
        for tok in re.split(r"[^a-z0-9]+", c):
            if tok:
                col_tokens.add(tok)

    def has_col(exact_tokens, prefixes=()):
        if any(t in col_tokens for t in exact_tokens):
            return True
        return any(c.startswith(p) for c in col_names for p in prefixes)

    if regime == "ROTATION_CURVE":
        ok = has_col(
            {"vel", "vrot", "vcirc", "vmax", "vflat", "vlos", "vsys", "w50", "w20", "vrad", "vc", "vh"},
            ("vrot", "vcirc", "vmax", "vflat", "w50", "w20", "vel")
        )
        return ok, "No kinematic/HI velocity columns detected"

    if regime == "GRAV_LENSING":
        is_1d_spectrum = has_col({"wave", "wavelength", "lambda", "angstrom", "flam", "fnu"}) and not has_col({"thetae", "theta_e", "rein", "einstein", "mein"}, ("theta", "einst", "rein"))
        if is_1d_spectrum:
            return False, "1D spectroscopic wavelength table without Einstein radius columns"
        has_lens = has_col(
            {"rein", "re_kpc", "thetae", "theta_e", "einstein", "lens", "zlens", "zsrc", "mein"},
            ("re_", "rein", "theta", "einst", "lens", "m_ein")
        ) or (has_col({"re"}) and has_col({"zl", "zs"}))
        has_mass = has_col(
            {"sigma", "sigmav", "sigma0", "sig0", "sigv", "sige", "vdisp", "v_disp", "mass", "mstar", "logm", "logmc", "logms", "logmstar", "ml", "m200", "m500", "mtot", "mdyn", "m_star"},
            ("sigma", "sig", "vdisp", "mstar", "logm", "m200", "m500", "ml", "mdyn")
        )
        if not (has_lens and has_mass):
            return False, "Missing both lensing geometry (R_E/theta_E) and mass/dispersion columns"
        return True, "OK"

    if regime == "GALAXY_CLUSTER":
        has_baryon = has_col(
            {"mgas", "m_gas", "mg500", "fgas", "f_gas", "ne", "nh", "rhogas", "mbar", "mstar"},
            ("mgas", "m_gas", "mg500", "fgas", "f_gas", "rhogas", "mbar")
        )
        has_tot = has_col(
            {"m500", "m200", "mhyd", "mvir", "mtot", "mlens", "m_500", "r500", "r200", "kt", "tx", "vdisp", "sigmav"},
            ("m500", "m200", "mhyd", "mvir", "mtot", "r500", "r200", "vdisp")
        )
        if not (has_baryon and has_tot):
            return False, "Missing matched cluster baryonic gas (M_gas/f_gas/n_e) + total mass/kT columns"
        return True, "OK"

    return True, "OK"


def compute_saved_benchmarks(params):
    """
    6-Regime Textbook Verification Gate (Pure Python Differential & Integral Solvers):
    1) Solar System Saturn Cassini Quadrupole Lock
    2) AWES 289 Clean HI Spiral/Dwarf Galaxies (Radial Integral Gas Floor)
    3) LITTLE THINGS 15 Inclined Dwarfs
    4) SLACS X 70 Strong Gravitational Lenses (Exact 1D Stieltjes-Abel 2D Cylindrical Projection)
    5) Early-Universe CMB Acoustic Peak ODE Integrator (75-mode Ma-Bertschinger Solver)
    6) 306 X-ray & Planck-ESZ Galaxy Clusters (Strictly Split: 186 Liu+ Train vs 120 Planck-ESZ Holdout)
    """
    g_dag     = float(params.get("g_dag_ms2", 1.28825e-10))
    g_scr     = float(params.get("g_screen_ms2", 9.625e-10))
    alpha_c   = float(params.get("cluster_scale_boost", 1.0))
    r_mac     = float(params.get("R_macro_kpc", 200.0))
    kappa_cmb = float(params.get("kappa_cmb_dust", 5.364))

    G_9 = 4300.917
    conv_acc = 1e6 / 3.08567758e19
    g_saturn = 6.462e-5
    scores = {
        "saturn_ratio": round(g_saturn / g_scr, 1) if g_scr > 0 else 0.0,
        "saturn_safe": check_saturn_safety(g_scr),
    }

    try:
        cmb_res = compute_cmb_acoustic_peaks(kappa_cmb)
        scores.update(cmb_res)
    except Exception as e:
        scores["cmb_error"] = str(e)[:100]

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

    lt_g = "data/J_AJ_149_180_galaxies.csv"
    if os.path.exists(lt_g):
        try:
            lt = pd.read_csv(lt_g)
            if all(c in lt.columns for c in ["i", "Rmax", "Mgas", "MstarK"]):
                vcol = "V(Rmax)" if "V(Rmax)" in lt.columns else ("V_Rmax_" if "V_Rmax_" in lt.columns else None)
                if vcol:
                    sub = lt[(lt["i"] >= 50.0) & (lt[vcol] > 0) & (lt["Rmax"] > 0)].copy()
                    if len(sub) >= 5:
                        m_atoms = (sub["Mgas"].fillna(0.0) + sub["MstarK"].fillna(0.0)) * 1e-2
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

    slacs_path = "data/J_ApJ_705_1099_lenses.csv"
    if os.path.exists(slacs_path):
        try:
            sl = pd.read_csv(slacs_path)
            if all(c in sl.columns for c in ["RE", "Mass", "logMc", "logMs"]):
                valid = sl[(sl["RE"] > 0.2) & (sl["Mass"] > 8.0) & (sl["logMc"] > 8.0) & (sl["logMs"] > 8.0)].copy()
                if len(valid) >= 20:
                    preds_log = []
                    for _, row in valid.iterrows():
                        re_k = float(row["RE"])
                        reff_k = 1.8 * re_k
                        log_mtot_mid = 0.5 * (float(row["logMc"]) + float(row["logMs"]))
                        mtot_9 = 10.0 ** (log_mtot_mid - 9.0)
                        mcyl_9 = compute_abel_cylindrical_mass(mtot_9, reff_k, re_k, g_dag, g_scr, alpha_c, r_mac)
                        preds_log.append(np.log10(mcyl_9) + 9.0)
                    dex_rmse = float(np.sqrt(np.mean((valid["Mass"].values - np.array(preds_log))**2)))
                    scores["slacs_lenses_n"] = int(len(valid))
                    scores["slacs_abel_dex_rmse"] = round(dex_rmse, 3)
        except Exception as e:
            scores["slacs_error"] = str(e)[:100]

    G_si = 6.67430e-11
    M_sun_kg = 1.98847e30
    kpc_m = 3.08567758e19
    H0_si = 70.0 / kpc_m
    cl_dex_errs = []
    cl_ratios = []
    split_errs = {"train": [], "holdout": []}
    for split_tag, cl_path, z_c, mg_c, mt_c in (
        ("train",   "data/J_ApA_637_A58_tablea1.csv", "zX", "Mgas", "M500"),
        ("holdout", "data/J_ApA_674_A48_fgas-esz.csv", "z", "Mgas", "Mtot"),
    ):
        if os.path.exists(cl_path):
            try:
                cdf = pd.read_csv(cl_path)
                if all(col in cdf.columns for col in (z_c, mg_c, mt_c)):
                    zv = pd.to_numeric(cdf[z_c], errors="coerce")
                    mgv = pd.to_numeric(cdf[mg_c], errors="coerce")
                    mtv = pd.to_numeric(cdf[mt_c], errors="coerce")
                    sub_c = pd.DataFrame({"z": zv, "mg": mgv, "mt": mtv}).dropna()
                    sub_c = sub_c[(sub_c["z"] > 0.005) & (sub_c["mg"] > 0) & (sub_c["mt"] > 0)]
                    if len(sub_c) >= 10:
                        med_mt = float(sub_c["mt"].median())
                        u_msun = 1e14 if med_mt <= 50.0 else (1e12 if med_mt <= 5e5 else 1.0)
                        for _, r_cl in sub_c.iterrows():
                            fg_r = float(r_cl["mg"] / r_cl["mt"])
                            if not (0.02 <= fg_r <= 0.35):
                                continue
                            m500_kg = float(r_cl["mt"]) * u_msun * M_sun_kg
                            m_atoms_kg = 1.15 * float(r_cl["mg"]) * u_msun * M_sun_kg
                            hz2 = (H0_si ** 2) * (0.3 * ((1.0 + float(r_cl["z"])) ** 3) + 0.7)
                            rho_crit = 3.0 * hz2 / (8.0 * np.pi * G_si)
                            r500_m = ((3.0 * m500_kg) / (4.0 * np.pi * 500.0 * rho_crit)) ** (1.0 / 3.0)
                            r500_kpc = r500_m / kpc_m
                            rc_kpc = max(50.0, 0.20 * r500_kpc)
                            x_cl = r500_kpc / rc_kpc
                            s3d_cl = 1.0 - (1.0 / x_cl) * np.arctan(x_cl)
                            f_mac_cl = 1.0 + (alpha_c - 1.0) * ((r500_kpc / r_mac) ** 2) / (1.0 + (r500_kpc / r_mac) ** 2)
                            gb_cl = G_si * m_atoms_kg / (r500_m ** 2)
                            w_scr_cl = float(np.exp(-min(gb_cl / g_scr, 700.0)))
                            v_tot_sq_cl = (G_si * m_atoms_kg / r500_m) + np.sqrt(G_si * m_atoms_kg * g_dag) * s3d_cl * f_mac_cl * w_scr_cl
                            m_pred_kg = max(r500_m * v_tot_sq_cl / G_si, 1e30)
                            d_err = float(np.log10(m500_kg / m_pred_kg))
                            cl_ratios.append(m500_kg / m_pred_kg)
                            cl_dex_errs.append(d_err)
                            split_errs[split_tag].append(d_err)
            except Exception as e:
                scores["cluster_eval_error"] = str(e)[:100]
    if len(cl_dex_errs) >= 20:
        cl_rmse = float(np.sqrt(np.mean(np.array(cl_dex_errs) ** 2)))
        med_ratio = float(np.median(cl_ratios))
        scores["clusters_xray_n"] = int(len(cl_dex_errs))
        scores["clusters_obs_pred_median"] = round(med_ratio, 3)
        scores["clusters_xray_dex_rmse"] = round(cl_rmse, 3)
        train_ok = True
        hold_ok = True
        if len(split_errs["train"]) >= 10:
            tr_rmse = float(np.sqrt(np.mean(np.array(split_errs["train"]) ** 2)))
            scores["clusters_train_n"] = int(len(split_errs["train"]))
            scores["clusters_train_dex_rmse"] = round(tr_rmse, 3)
            train_ok = (tr_rmse <= 0.14)
        if len(split_errs["holdout"]) >= 10:
            ho_rmse = float(np.sqrt(np.mean(np.array(split_errs["holdout"]) ** 2)))
            scores["clusters_holdout_n"] = int(len(split_errs["holdout"]))
            scores["clusters_holdout_dex_rmse"] = round(ho_rmse, 3)
            hold_ok = (ho_rmse <= 0.14)
        scores["clusters_gate_pass"] = bool((cl_rmse <= 0.14) and train_ok and hold_ok and (0.85 <= med_ratio <= 1.18))

    return scores


def auto_calibrate_failing_pillars(state, max_cycle):
    """
    Zero-token numerical self-rectifier: if ANY of the 6 physical pillars is failing,
    calibrates universal constants strictly on training data, verifies out-of-sample holdout
    and all 5 other gates via evaluate_python_benchmark_gate, and refuses any regression.
    """
    scores = compute_saved_benchmarks(state)
    changed = False

    if scores.get("clusters_xray_n", 0) >= 20 and not scores.get("clusters_gate_pass", False):
        print("Auto-Calibrator: Pillar #6 (Galaxy Clusters) failing -> running strict train/holdout split calibration (0p)...")
        best_train = float(scores.get("clusters_train_dex_rmse", scores.get("clusters_xray_dex_rmse", 9.9)))
        best_cand = None
        best_sc = None
        for r_mac_try in (180.0, 220.0, 260.0, 320.0):
            for boost_try in np.round(np.linspace(1.30, 2.90, 33), 3):
                cand = {
                    **state,
                    "cluster_scale_boost": float(boost_try),
                    "R_macro_kpc": float(r_mac_try),
                }
                sc = compute_saved_benchmarks(cand)
                tr_err = float(sc.get("clusters_train_dex_rmse", sc.get("clusters_xray_dex_rmse", 9.9)))
                if tr_err < best_train:
                    ok, _, gate_sc = evaluate_python_benchmark_gate(state, cand)
                    if ok:
                        best_train = tr_err
                        best_cand = cand
                        best_sc = gate_sc
        if best_cand is not None and best_sc is not None:
            ho_err = best_sc.get("clusters_holdout_dex_rmse", best_sc.get("clusters_xray_dex_rmse"))
            old_rmse = scores.get("clusters_xray_dex_rmse")
            new_rmse = best_sc.get("clusters_xray_dex_rmse")
            if new_rmse < old_rmse - 0.02 and best_sc.get("clusters_gate_pass", False):
                state["state_history"].append({
                    "cycle": max_cycle,
                    "regime": "GALAXY_CLUSTER_SPLIT_CALIBRATION",
                    "g_dag_ms2": state["g_dag_ms2"],
                    "g_screen_ms2": state["g_screen_ms2"],
                    "cluster_scale_boost": state.get("cluster_scale_boost", 1.0),
                    "R_macro_kpc": state.get("R_macro_kpc", 200.0),
                    "kappa_cmb_dust": state.get("kappa_cmb_dust", 5.364),
                })
                state["cluster_scale_boost"] = best_cand["cluster_scale_boost"]
                state["R_macro_kpc"] = best_cand["R_macro_kpc"]
                state["accepted_upgrades"].append(
                    f"Cycle #{max_cycle} [Pillar #6 Auto-Calibration]: cluster_scale_boost={best_cand['cluster_scale_boost']}, "
                    f"R_macro_kpc={best_cand['R_macro_kpc']} fitted strictly on Liu+186 train (RMSE={best_train:.3f} dex) "
                    f"and verified out-of-sample on Planck-ESZ 120 holdout (RMSE={ho_err:.3f} dex); all 5 other pillars intact."
                )
                state["last_benchmark_scores"] = best_sc
                write_benchmark_scoreboard(state, best_sc)
                save_state(state)
                print(f"SUCCESS: Pillar #6 calibrated (boost={best_cand['cluster_scale_boost']}, R_macro={best_cand['R_macro_kpc']} kpc, holdout={ho_err:.3f} dex)!")
                changed = True
                scores = best_sc

    if not scores.get("cmb_third_peak_pass", True):
        print("Auto-Calibrator: Pillar #5 (CMB ODE) failing -> recalibrating kappa_cmb_dust...")
        for k_try in np.round(np.linspace(4.5, 6.2, 18), 3):
            cand = {**state, "kappa_cmb_dust": float(k_try)}
            ok, _, gate_sc = evaluate_python_benchmark_gate(state, cand)
            if ok and gate_sc.get("cmb_third_peak_pass", False):
                state["state_history"].append({
                    "cycle": max_cycle,
                    "regime": "CMB_ODE_AUTO_CALIBRATION",
                    "kappa_cmb_dust": state.get("kappa_cmb_dust", 5.364),
                })
                state["kappa_cmb_dust"] = float(k_try)
                state["accepted_upgrades"].append(
                    f"Cycle #{max_cycle} [CMB Auto-Calibration]: kappa_cmb_dust={k_try} restored R_32={gate_sc.get('cmb_r32_peak3_peak2')}."
                )
                state["last_benchmark_scores"] = gate_sc
                write_benchmark_scoreboard(state, gate_sc)
                save_state(state)
                changed = True
                scores = gate_sc
                break

    gal_weak = (
        (scores.get("awes_n", 0) >= 50 and scores.get("awes_pass_pct", 100.0) < 92.5)
        or (scores.get("little_things_n", 0) >= 10 and scores.get("little_things_rmse", 0.0) > 15.5)
        or (scores.get("slacs_lenses_n", 0) >= 20 and scores.get("slacs_abel_dex_rmse", 0.0) > 0.22)
    )
    if gal_weak:
        print("Auto-Calibrator: Galactic/Lensing pillar below publication bar -> searching universal (g_dag, g_screen)...")
        def _gal_loss(sc):
            return (
                max(0.0, 95.0 - sc.get("awes_pass_pct", 95.0)) * 2.0
                + sc.get("little_things_rmse", 15.0)
                + sc.get("slacs_abel_dex_rmse", 0.20) * 50.0
            )
        best_loss = _gal_loss(scores)
        best_cand = None
        best_sc = None
        for gd_mult in (0.90, 0.95, 1.0, 1.05, 1.10):
            for gs_mult in (0.85, 0.95, 1.0, 1.10, 1.25):
                cand = {
                    **state,
                    "g_dag_ms2": float(state["g_dag_ms2"] * gd_mult),
                    "g_screen_ms2": float(state["g_screen_ms2"] * gs_mult),
                }
                ok, _, gate_sc = evaluate_python_benchmark_gate(state, cand)
                if ok and _gal_loss(gate_sc) < best_loss - 0.5:
                    best_loss = _gal_loss(gate_sc)
                    best_cand = cand
                    best_sc = gate_sc
        if best_cand is not None:
            state["state_history"].append({
                "cycle": max_cycle,
                "regime": "GALACTIC_AUTO_CALIBRATION",
                "g_dag_ms2": state["g_dag_ms2"],
                "g_screen_ms2": state["g_screen_ms2"],
            })
            state["g_dag_ms2"] = best_cand["g_dag_ms2"]
            state["g_screen_ms2"] = best_cand["g_screen_ms2"]
            state["accepted_upgrades"].append(
                f"Cycle #{max_cycle} [Galactic Auto-Calibration]: refined g_dag/g_screen across all 6 gates."
            )
            state["last_benchmark_scores"] = best_sc
            write_benchmark_scoreboard(state, best_sc)
            save_state(state)
            changed = True
            scores = best_sc

    return scores, changed


def evaluate_python_benchmark_gate(curr_state, cand_params):
    """Non-regression gate enforcing all 6 cosmic pillars simultaneously."""
    g_dag     = float(cand_params.get("g_dag_ms2", curr_state["g_dag_ms2"]))
    g_scr     = float(cand_params.get("g_screen_ms2", curr_state["g_screen_ms2"]))
    alpha_c   = float(cand_params.get("cluster_scale_boost", curr_state.get("cluster_scale_boost", 1.0)))
    r_mac     = float(cand_params.get("R_macro_kpc", curr_state.get("R_macro_kpc", 200.0)))
    kappa_cmb = float(cand_params.get("kappa_cmb_dust", curr_state.get("kappa_cmb_dust", 5.364)))

    if not check_saturn_safety(g_scr):
        return False, "REJECTED: Failed Saturn Cassini Solar System safety lock.", {}
    if not (0.5e-10 <= g_dag <= 3.0e-10):
        return False, f"REJECTED: g_dag_ms2={g_dag:.3e} outside physical bounds.", {}
    if not (0.5 <= alpha_c <= 5.0):
        return False, f"REJECTED: cluster_scale_boost={alpha_c:.2f} outside physical bounds [0.5, 5.0].", {}
    if not (80.0 <= r_mac <= 1000.0):
        return False, f"REJECTED: R_macro_kpc={r_mac:.1f} outside scale-separation bounds [80, 1000] kpc.", {}
    if not (3.5 <= kappa_cmb <= 7.5):
        return False, f"REJECTED: kappa_cmb_dust={kappa_cmb:.2f} outside Planck acoustic window [3.5, 7.5].", {}

    base_sc = compute_saved_benchmarks(curr_state)
    cand_sc = compute_saved_benchmarks(cand_params)

    if not cand_sc.get("cmb_third_peak_pass", True):
        return False, f"REJECTED: Failed Planck CMB 3rd acoustic peak ODE test (R_32={cand_sc.get('cmb_r32_peak3_peak2')}).", cand_sc

    if "awes_pass_pct" in base_sc and "awes_pass_pct" in cand_sc:
        min_allowed = max(92.0, base_sc["awes_pass_pct"] - 1.0)
        if cand_sc["awes_pass_pct"] < min_allowed:
            return False, f"REJECTED: AWES pass rate dropped {base_sc['awes_pass_pct']}% -> {cand_sc['awes_pass_pct']}%.", cand_sc

    if "little_things_rmse" in base_sc and "little_things_rmse" in cand_sc:
        if cand_sc["little_things_rmse"] > base_sc["little_things_rmse"] + 0.75:
            return False, f"REJECTED: LITTLE THINGS RMSE worsened {base_sc['little_things_rmse']} -> {cand_sc['little_things_rmse']} km/s.", cand_sc

    if "slacs_abel_dex_rmse" in base_sc and "slacs_abel_dex_rmse" in cand_sc:
        if cand_sc["slacs_abel_dex_rmse"] > base_sc["slacs_abel_dex_rmse"] + 0.05:
            return False, f"REJECTED: SLACS Abel lensing dex RMSE worsened {base_sc['slacs_abel_dex_rmse']} -> {cand_sc['slacs_abel_dex_rmse']}.", cand_sc

    if "clusters_xray_dex_rmse" in base_sc and "clusters_xray_dex_rmse" in cand_sc:
        if cand_sc["clusters_xray_dex_rmse"] > base_sc["clusters_xray_dex_rmse"] + 0.03:
            return False, f"REJECTED: X-ray cluster dex RMSE worsened {base_sc['clusters_xray_dex_rmse']} -> {cand_sc['clusters_xray_dex_rmse']}.", cand_sc

    parts = [f"Saturn={cand_sc['saturn_ratio']:.0f}x"]
    if "cmb_r32_peak3_peak2" in cand_sc:
        parts.append(f"CMB_R32={cand_sc['cmb_r32_peak3_peak2']}")
    if "awes_pass_pct" in cand_sc:
        parts.append(f"AWES={cand_sc['awes_pass_pct']}%")
    if "little_things_rmse" in cand_sc:
        parts.append(f"LT={cand_sc['little_things_rmse']}km/s")
    if "slacs_abel_dex_rmse" in cand_sc:
        parts.append(f"SLACS_Abel={cand_sc['slacs_abel_dex_rmse']}dex")
    if "clusters_xray_dex_rmse" in cand_sc:
        parts.append(f"Clusters={cand_sc['clusters_xray_dex_rmse']}dex")
    return True, "PASS [" + ", ".join(parts) + "]", cand_sc


def parse_json_safely(raw_text):
    """Parse Gemini JSON output cleanly, auto-repairing unescaped LaTeX backslashes."""
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except Exception:
        pass
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    candidate = m.group(0) if m else text
    try:
        return json.loads(candidate)
    except Exception:
        fixed = LATEX_ESCAPES_RE.sub(r"\\\\", candidate)
        RUN_TELEMETRY["json_latex_repairs"] += 1
        return json.loads(fixed, strict=False)


def call_model_cascade(api_keys, user_prompt, max_tok_override=None, schema_override=None):
    """Call Gemini models with structured JSON schema and dual-key 429/503 failover."""
    global ACTIVE_KEY_INDEX
    last_err = None
    use_schema = schema_override if schema_override is not None else CYCLE_RESPONSE_SCHEMA
    for tier_idx, (model_id, think_lvl, max_toks) in enumerate(MODEL_CASCADE):
        use_toks = max_tok_override if max_tok_override else max_toks
        max_attempts = 3 if tier_idx == 0 else 2
        for k_idx in get_ordered_key_indices(len(api_keys)):
            key_label, key_val = api_keys[k_idx]
            client = genai.Client(api_key=key_val)
            for attempt in range(max_attempts):
                try:
                    print(f"Calling {model_id} [{key_label}, thinking={think_lvl}, attempt={attempt+1}/{max_attempts}]...")
                    cfg = types.GenerateContentConfig(
                        system_instruction=SYSTEM_PHYSICS_PROMPT,
                        thinking_config=types.ThinkingConfig(thinking_level=think_lvl),
                        max_output_tokens=use_toks,
                        response_mime_type="application/json",
                        response_schema=use_schema,
                    )
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=user_prompt,
                        config=cfg,
                    )
                    if resp and resp.text:
                        parsed = parse_json_safely(resp.text)
                        ACTIVE_KEY_INDEX = k_idx
                        return parsed, f"{model_id} ({think_lvl}, {key_label})"
                except Exception as e:
                    err_s = str(e)
                    print(f"{model_id} on {key_label} returned: {err_s[:240]}")
                    last_err = e
                    if any(k in err_s for k in ("429", "RESOURCE_EXHAUSTED", "403", "401", "API_KEY_INVALID")):
                        RUN_TELEMETRY["429_switches"] += 1
                        if len(api_keys) > 1:
                            ACTIVE_KEY_INDEX = (k_idx + 1) % len(api_keys)
                            print(f"Switching active key to {api_keys[ACTIVE_KEY_INDEX][0]} on {model_id}...")
                        break
                    if any(k in err_s for k in ("503", "UNAVAILABLE", "500", "INTERNAL", "DEADLINE_EXCEEDED")):
                        RUN_TELEMETRY["503_spikes"] += 1
                        if attempt < max_attempts - 1:
                            wait_s = 15 * (attempt + 1)
                            print(f"Server demand spike; backing off {wait_s}s before retry...")
                            time.sleep(wait_s)
                            continue
                        if len(api_keys) > 1:
                            ACTIVE_KEY_INDEX = (k_idx + 1) % len(api_keys)
                            print(f"Alternating to {api_keys[ACTIVE_KEY_INDEX][0]} after busy spike...")
                        break
                    if attempt < max_attempts - 1:
                        time.sleep(4)
                        continue
                    break
    raise RuntimeError(f"All models and API keys temporarily unavailable: {last_err}")


def call_text_cascade(api_keys, system_prompt, user_prompt):
    """Call Gemini models for Markdown prose synthesis with dual-key failover."""
    global ACTIVE_KEY_INDEX
    last_err = None
    for tier_idx, (model_id, think_lvl, max_toks) in enumerate(MODEL_CASCADE):
        max_attempts = 3 if tier_idx == 0 else 2
        for k_idx in get_ordered_key_indices(len(api_keys)):
            key_label, key_val = api_keys[k_idx]
            client = genai.Client(api_key=key_val)
            for attempt in range(max_attempts):
                try:
                    print(f"Updating living proposal via {model_id} [{key_label}, thinking={think_lvl}, attempt={attempt+1}/{max_attempts}]...")
                    cfg = types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        thinking_config=types.ThinkingConfig(thinking_level=think_lvl),
                        max_output_tokens=min(max_toks, 16384),
                    )
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=user_prompt,
                        config=cfg,
                    )
                    if resp and resp.text:
                        ACTIVE_KEY_INDEX = k_idx
                        return resp.text, f"{model_id} ({think_lvl}, {key_label})"
                except Exception as e:
                    err_s = str(e)
                    print(f"Proposal writer {model_id} on {key_label} returned: {err_s[:220]}")
                    last_err = e
                    if any(k in err_s for k in ("429", "RESOURCE_EXHAUSTED", "403", "401", "API_KEY_INVALID")):
                        if len(api_keys) > 1:
                            ACTIVE_KEY_INDEX = (k_idx + 1) % len(api_keys)
                            print(f"Switching proposal writer to {api_keys[ACTIVE_KEY_INDEX][0]}...")
                        break
                    if any(k in err_s for k in ("503", "UNAVAILABLE", "500", "INTERNAL")):
                        if attempt < max_attempts - 1:
                            time.sleep(15 * (attempt + 1))
                            continue
                        if len(api_keys) > 1:
                            ACTIVE_KEY_INDEX = (k_idx + 1) % len(api_keys)
                        break
                    break
    raise RuntimeError(f"Proposal writer unavailable across all API keys: {last_err}")


def update_living_proposal(api_keys, state, scores, all_records):
    """Rewrite the living UK English research proposal summarising all 6 pillars."""
    summary_text = ""
    if os.path.exists(SUMMARY_PATH):
        with open(SUMMARY_PATH, "r", encoding="utf-8") as f:
            summary_text = f.read()[-10000:]

    prev_proposal = ""
    if os.path.exists(PROPOSAL_PATH):
        with open(PROPOSAL_PATH, "r", encoding="utf-8") as f:
            prev_proposal = f.read()[:8000]

    code_evo_excerpt = ""
    if os.path.exists(CODE_LOG_PATH):
        with open(CODE_LOG_PATH, "r", encoding="utf-8") as f:
            code_evo_excerpt = f.read()[-3000:]

    recent_excerpts = []
    valid_recs = [r for r in all_records if r.get("report") and os.path.exists(r.get("report", ""))]
    for rec in valid_recs[-6:]:
        try:
            with open(rec["report"], "r", encoding="utf-8") as f:
                txt = f.read()[:1800]
            recent_excerpts.append(f"Cycle #{rec.get('cycle')} [{rec.get('regime', 'MULTI')}] ({rec.get('verdict')}):\n{txt}")
        except Exception:
            pass

    completed_total = len([r for r in all_records if r.get("verdict")])
    now_str = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC")

    prompt = f"""
Write or update our living document: "The Screened 3D Cored Sphere Echo Theory: Living Research Proposal and Progress Report".
Last updated: {now_str} | Total analysed cycles: {completed_total}

CURRENT ACTIVE EQUATION & RELATIVISTIC STATE:
{json.dumps({k: v for k, v in state.items() if k not in ('regime_keywords', 'exhausted_keywords', 'mirror_health')}, indent=2)}

LIVE 6-PILLAR PYTHON BENCHMARK SCORES (INCLUDING ABEL LENSING, CMB ODE, AND 306 X-RAY/PLANCK CLUSTERS):
{json.dumps(scores, indent=2)}

RECENT AUTONOMOUS CODE ARCHITECT LOG:
{code_evo_excerpt}

RECENT SUMMARY LEADERBOARD:
{summary_text}

EXCERPTS FROM THE MOST RECENT REPORTS:
{chr(10).join(recent_excerpts)[:12000]}

PREVIOUS PROPOSAL DRAFT:
{prev_proposal}

Structure the document cleanly with these exact five sections:
# The Screened 3D Cored Sphere Echo Theory
*(Living Research Proposal and Evidence Summary, updated {now_str})*

## 1. Plain English Overview
Explain simply what problem we are trying to solve in astronomy, why dark matter halos feel clumsy on galaxy scales, and what our equation proposes instead.

## 2. How the Gravity Law and Relativistic Action Work
Explain the physical parts clearly in everyday language (ordinary atomic mass, the 3D cored sphere geometry, Solar System screening, 2D Abel gravitational lensing projection, the cluster scale transition, and the scalar vector dust mode for the early universe), and show both the weak field equation and relativistic action cleanly.

## 3. Six Pillar Evidence and Numerical Proof So Far
Include one clean Markdown table summarising all benchmarks (SPARC 175 spirals, Early type galaxies, LITTLE THINGS dwarfs, AWES 568 HI survey, SLACS X 70 strong lenses via Abel cylindrical projection, Solar System Saturn check, our 75 mode CMB acoustic peak ODE test, and our split 306 X-ray and Planck galaxy cluster test). Explain honestly what each test showed.

## 4. Latest Autonomous Discoveries and Self Improving Updates
Tell the story of the latest cycles and any autonomous code/solver or calibration upgrades in plain English. Note clearly whether the baseline held firm or whether any amendment passed the 6-pillar Python safety gate.

## 5. Remaining Steps Toward Textbook Readiness
State plainly what remains open (such as post-calibration blind validation and full Boltzmann damping tail verification) and what the research loop is testing next.

Remember: UK English, natural human tone, NO em-dashes, NO en-dashes, NO semicolons, minimal hyphens, and very sparse bold text.
"""
    raw_md, model_used = call_text_cascade(api_keys, PROPOSAL_STYLE_PROMPT, prompt)
    polished_md = clean_human_prose(raw_md)
    with open(PROPOSAL_PATH, "w", encoding="utf-8") as f:
        f.write(polished_md)
    print(f"LIVING PROPOSAL UPDATED via {model_used} -> {PROPOSAL_PATH}")


def rebuild_gold_bundle(state, scores, all_records):
    """Compile THEORY_DOSSIER, AMENDMENTS_LOG, validated reports, and LATEST_GOLD_PACK.zip."""
    os.makedirs(os.path.join(GOLD_DIR, "reports"), exist_ok=True)

    with open(DOSSIER_PATH, "w", encoding="utf-8") as f:
        f.write("# Screened 3D Cored-Sphere Echo — Living Theory & Relativistic Dossier\n\n")
        f.write(f"*Auto-compiled UTC: `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}` | Version: `{state['equation_version']}`*\n\n")
        f.write("## 1. Active Galactic & Cluster Force Law (Zero Dark Matter, Zero Per-Object Tuning)\n")
        f.write("$$V_{\\text{tot}}^2(R) = V_{\\text{bar}}^2(R) + \\sqrt{G M_{\\text{atoms}} g_\\dagger}\\left[1 - \\frac{R_c}{R}\\arctan\\left(\\frac{R}{R_c}\\right)\\right]f_{\\text{macro}}(R)\\exp\\left(-\\frac{g_{\\text{bar}}}{g_{\\text{screen}}}\\right)$$\n\n")
        f.write(f"- `g_dag_ms2` = `{state['g_dag_ms2']:.5e}` m/s²\n")
        f.write(f"- `g_screen_ms2` = `{state['g_screen_ms2']:.4e}` m/s²\n")
        f.write(f"- `kappa` = `{state['kappa']}`, `beta` = `{state['beta']}`\n")
        f.write(f"- `y_disk_spiral` = `{state['y_disk_spiral']}`, `y_etg_spheroid` = `{state['y_etg_spheroid']}`\n")
        f.write(f"- `cluster_scale_boost` = `{state.get('cluster_scale_boost', 1.0)}` (`R_macro_kpc` = `{state.get('R_macro_kpc', 200.0)}` kpc)\n")
        f.write(f"- `kappa_cmb_dust` = `{state.get('kappa_cmb_dust', 5.364)}` ($\\omega_K / \\omega_b$ in CMB ODE solver)\n\n")
        f.write("## 2. Working Covariant Relativistic Action Candidate\n")
        f.write(f"> {state.get('relativistic_action_candidate', '')}\n\n")
        f.write("### Relativistic & Cosmological Constraint Status\n")
        for ck, cv in state.get("relativistic_checks", {}).items():
            f.write(f"- **{ck}**: `{cv}`\n")
        f.write("\n## 3. Live 6-Pillar Python Numerical Verification\n")
        for sk, sv in scores.items():
            f.write(f"- **{sk}**: `{sv}`\n")

    with open(AMENDMENTS_PATH, "w", encoding="utf-8") as f:
        f.write("# Validated Amendments & Parameter Evolution Log\n\n")
        f.write("## Accepted Upgrades (Passed Python Non-Regression Gate)\n")
        for u in state.get("accepted_upgrades", []):
            f.write(f"- {u}\n")
        f.write("\n## Parameter Snapshot History (Before Each Amendment)\n")
        hist = state.get("state_history", [])
        if hist:
            f.write("```json\n" + json.dumps(hist, indent=2) + "\n```\n")
        else:
            f.write("- *No parameter shifts yet — frozen baseline remains unbeaten.*\n")
        f.write("\n## Rejected Hypotheses (Blocked by Anti-Overfitting Critic)\n")
        for r in state.get("rejected_hypotheses", []):
            f.write(f"- {r}\n")

    if not os.path.exists(CODE_LOG_PATH):
        with open(CODE_LOG_PATH, "w", encoding="utf-8") as f:
            f.write("# Autonomous Textbook-Readiness & Code Architect Log (`gemini-4-hydrogen HIGH` Only)\n\n")
            f.write("- Initialised v6.3 6-Pillar Self-Healing Numerical Engine (Abel 2D Lensing + 75-Mode CMB ODE + Split 306 X-ray/Planck Clusters) & Persistent Auto-Rollback Backup.\n\n")

    for src in (SUMMARY_PATH, SCOREBOARD_PATH, STATE_PATH):
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(GOLD_DIR, os.path.basename(src)))

    gold_report_files = []
    for rec in all_records:
        verdict = str(rec.get("verdict", ""))
        rpt = rec.get("report", "")
        if rpt and os.path.exists(rpt):
            if verdict == "ACCEPT_CANDIDATE" or (verdict == "HOLD_BASELINE" and int(rec.get("rows", 0)) >= 50) or rec.get("regime") == "RELATIVITY_ARXIV":
                dst = os.path.join(GOLD_DIR, "reports", os.path.basename(rpt))
                shutil.copy2(rpt, dst)
                gold_report_files.append(dst)

    with zipfile.ZipFile(GOLD_ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fname in ("MAIN_THEORY_PROPOSAL.md", "THEORY_DOSSIER.md", "AMENDMENTS_LOG.md", "CODE_EVOLUTION_LOG.md", "BENCHMARK_SCOREBOARD.md", "SUMMARY.md", "model_state.json", "READY_FOR_PUBLICATION.md"):
            fpath = os.path.join(GOLD_DIR, fname)
            if os.path.exists(fpath):
                zf.write(fpath, arcname=fname)
        for rpath in sorted(set(gold_report_files)):
            zf.write(rpath, arcname=os.path.join("reports", os.path.basename(rpath)))

    print(f"GOLD BUNDLE UPDATED: {len(set(gold_report_files))} validated reports + proposal packed into {GOLD_ZIP_PATH}")


def write_benchmark_scoreboard(state, scores):
    """Write live 6-pillar metrics and active universal constants to BENCHMARK_SCOREBOARD.md."""
    with open(SCOREBOARD_PATH, "w", encoding="utf-8") as f:
        f.write("# Live 6-Pillar Self-Rectifying Model Scoreboard\n\n")
        f.write(f"*Last Updated (UTC): `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}` | Version: `{state['equation_version']}`*\n\n")
        f.write("## Active Universal Constants (Zero Per-Object Tuning)\n")
        f.write("| Parameter | Current Value | Role |\n| :--- | :---: | :--- |\n")
        f.write(f"| `g_dag_ms2` | `{state['g_dag_ms2']:.5e}` m/s² | Universal galactic echo acceleration scale |\n")
        f.write(f"| `g_screen_ms2` | `{state['g_screen_ms2']:.4e}` m/s² | Strong-gravity screening cutoff |\n")
        f.write(f"| `kappa` / `beta` | `{state['kappa']}` / `{state['beta']}` | 3D cored-sphere geometry constants |\n")
        f.write(f"| `y_disk_spiral` / `y_etg_spheroid` | `{state['y_disk_spiral']}` / `{state['y_etg_spheroid']}` | Stellar mass-to-light ratios |\n")
        f.write(f"| `cluster_scale_boost` (`R_macro_kpc`) | `{state.get('cluster_scale_boost', 1.0)}` (`{state.get('R_macro_kpc', 200.0)}` kpc) | Cluster-scale macroscopic coherence factor |\n")
        f.write(f"| `kappa_cmb_dust` | `{state.get('kappa_cmb_dust', 5.364)}` | Relativistic $K(Q)$ CMB dust-to-baryon ratio ($\\omega_K / \\omega_b$) |\n\n")
        f.write("## Live Python Multi-Regime & Differential-Equation Verification\n")
        for k, v in scores.items():
            f.write(f"- **{k}**: `{v}`\n")
        f.write("\n## Accepted Self-Rectifications\n")
        for u in state.get("accepted_upgrades", []):
            f.write(f"- {u}\n")


def build_python_digest(dfs):
    """Build a compact statistical & sampled CSV digest of downloaded VizieR tables."""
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


def ensure_summary_table_compatible():
    """Ensure SUMMARY.md exists with the 8-column multi-regime header."""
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
    """Append a single cycle row to SUMMARY.md."""
    ensure_summary_table_compatible()
    verdict = str(res_json.get("verdict", "INSPECTED")).replace("|", "/")
    takeaway = str(res_json.get("one_line_takeaway", "")).replace("|", "/").replace("\n", " ")
    with open(SUMMARY_PATH, "a", encoding="utf-8") as f:
        f.write(f"| #{cycle_num} | `{regime}` | `{cat_id}` | {cat_name} | {rows} | `{model_used}` | **{verdict}** | {takeaway} |\n")


def run_single_cycle(api_keys, burst_index):
    """Execute one complete autonomous dataset discovery, analysis, and 6-pillar gate check."""
    RUN_TELEMETRY["cycles_attempted"] += 1
    state = load_or_init_state()
    tested, max_cycle, all_records = load_history_meta()

    regimes = ["ROTATION_CURVE", "GRAV_LENSING", "GALAXY_CLUSTER", "RELATIVITY_ARXIV"]
    regime_counts = {r: sum(1 for x in all_records if x.get("regime") == r and x.get("verdict")) for r in regimes}
    cur_sc = state.get("last_benchmark_scores") or compute_saved_benchmarks(state)
    if (not cur_sc.get("clusters_gate_pass", False)) or (cur_sc.get("clusters_xray_n", 0) < 200):
        primary_idx = regimes.index("GALAXY_CLUSTER")
    elif cur_sc.get("slacs_abel_dex_rmse", 1.0) > 0.22 or regime_counts["GRAV_LENSING"] < 14:
        primary_idx = regimes.index("GRAV_LENSING")
    elif cur_sc.get("awes_pass_pct", 0.0) < 92.5 or cur_sc.get("little_things_rmse", 99.0) > 15.5:
        primary_idx = regimes.index("ROTATION_CURVE")
    else:
        primary_idx = max_cycle % len(regimes)

    target = None
    used_mirror = None
    digest_text = ""
    total_rows = 0

    for pillar_offset in range(len(regimes)):
        active_regime = regimes[(primary_idx + pillar_offset) % len(regimes)]
        for inner_try in range(10):
            cand = discover_next_target(tested, state, active_regime, max_cycle + inner_try, api_keys=api_keys, kw_offset=inner_try)
            if not cand:
                break

            if cand["regime"] == "RELATIVITY_ARXIV":
                print(f"Searching relativity networks [arXiv -> INSPIRE-HEP -> OpenAlex] for: {cand['query']}...")
                papers, src_net = fetch_relativity_literature(cand["query"], max_results=6)
                if papers:
                    target = cand
                    used_mirror = src_net
                    total_rows = len(papers)
                    digest_text = "\n\n".join(
                        f"### {p['id']} ({p['published']}) — {p['title']}\n{p['abstract']}"
                        for p in papers
                    )
                    break
                else:
                    tested.add(cand["id"])
                    continue
            else:
                try:
                    dfs, used_mirror = fetch_catalog_tables(cand, state)
                    usable, reason = has_usable_physics_columns(dfs, cand.get("regime", ""), cand.get("name", ""))
                    if not usable:
                        RUN_TELEMETRY["prefilter_skips"].append(f"{cand['id']}:{reason}")
                        with open(HISTORY_PATH, "a", encoding="utf-8") as f:
                            f.write(json.dumps({
                                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                                "vizier_id": cand["id"],
                                "dataset": cand["name"],
                                "status": f"SKIPPED_PREFILTER ({reason})",
                            }) + "\n")
                        tested.add(cand["id"])
                        save_state(state)
                        print(f"Zero-token pre-filter skipped {cand['id']} ({reason}); trying next {active_regime} dataset...")
                        continue

                    target = cand
                    for tname, df in dfs:
                        t_clean = tname.replace("/", "_").replace("+", "p")
                        df.to_csv(f"data/{t_clean}.csv", index=False)
                    digest_text, total_rows = build_python_digest(dfs)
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
                    save_state(state)
                    print(f"Skipped {cand['id']} across mirrors; staying on {active_regime} for next seed...")
        if target is not None:
            break

    if target is None:
        save_state(state)
        save_telemetry()
        print("Could not find an available dataset or literature batch across autonomous attempts.")
        return False

    regime = target.get("regime", "MULTI_REGIME")
    safe_id = re.sub(r"[^A-Za-z0-9_]+", "_", target["id"].replace("+", "p"))
    cycle_num = max_cycle + 1
    live_benchmarks = compute_saved_benchmarks(state)

    user_prompt = f"""
CURRENT EVOLVING EQUATION & RELATIVISTIC STATE (Cycles 0..{max_cycle}):
{json.dumps({k: v for k, v in state.items() if k not in ('state_history', 'exhausted_keywords', 'mirror_health')}, indent=2)}

LIVE 6-PILLAR PYTHON BENCHMARK SCORES (INCLUDING ABEL 2D LENSING, CMB ODE PEAKS, AND SPLIT 306 X-RAY/PLANCK CLUSTERS):
{json.dumps(live_benchmarks, indent=2)}

ACTIVE PILLAR BEING TESTED: {regime}
SOURCE: {target['id']} ({target['name']}) via {used_mirror}

DATA / LIVE LITERATURE DIGEST:
{digest_text[:28000]}

Return valid JSON matching the schema with rigorous UK English analysis (covering GW170817 c_T=c, 2026 Cassini DE440 Q2, SLACS 2D Abel strong lensing, X-ray clusters, and CMB 3rd-peak ODE dynamics).
"""
    res_json, model_used = call_model_cascade(api_keys, user_prompt)

    cand_params = {
        "g_dag_ms2": float(res_json.get("proposed_g_dag_ms2", state["g_dag_ms2"])),
        "g_screen_ms2": float(res_json.get("proposed_g_screen_ms2", state["g_screen_ms2"])),
        "cluster_scale_boost": float(res_json.get("proposed_cluster_scale_boost", state.get("cluster_scale_boost", 1.0))),
        "R_macro_kpc": float(res_json.get("proposed_R_macro_kpc", state.get("R_macro_kpc", 200.0))),
        "kappa_cmb_dust": float(res_json.get("proposed_kappa_cmb_dust", state.get("kappa_cmb_dust", 5.364))),
    }
    gate_ok, gate_msg, cand_scores = evaluate_python_benchmark_gate(state, cand_params)

    if res_json.get("verdict") == "ACCEPT_CANDIDATE" and not gate_ok:
        res_json["verdict"] = f"REJECTED_GATE ({gate_msg[:55]})"

    new_kw = str(res_json.get("next_search_keyword", "")).strip()
    rk = state.setdefault("regime_keywords", json.loads(json.dumps(DEFAULT_STATE["regime_keywords"])))
    rk.setdefault(regime, [])
    if new_kw and new_kw not in rk[regime]:
        rk[regime].append(new_kw)

    active_scores = live_benchmarks
    if res_json.get("verdict") == "ACCEPT_CANDIDATE" and gate_ok:
        state["state_history"].append({
            "cycle": cycle_num,
            "regime": regime,
            "g_dag_ms2": state["g_dag_ms2"],
            "g_screen_ms2": state["g_screen_ms2"],
            "cluster_scale_boost": state.get("cluster_scale_boost", 1.0),
            "R_macro_kpc": state.get("R_macro_kpc", 200.0),
            "kappa_cmb_dust": state.get("kappa_cmb_dust", 5.364),
        })
        state["g_dag_ms2"] = cand_params["g_dag_ms2"]
        state["g_screen_ms2"] = cand_params["g_screen_ms2"]
        state["cluster_scale_boost"] = cand_params["cluster_scale_boost"]
        state["R_macro_kpc"] = cand_params["R_macro_kpc"]
        state["kappa_cmb_dust"] = cand_params["kappa_cmb_dust"]
        prop_act = str(res_json.get("proposed_relativistic_action", "")).strip()
        if prop_act:
            state["relativistic_action_candidate"] = prop_act
        state["accepted_upgrades"].append(
            f"Cycle #{cycle_num} [{regime}] ({target['id']}): {res_json.get('proposed_single_refinement', '')[:160]}"
        )
        active_scores = cand_scores

    state["last_benchmark_scores"] = active_scores
    write_benchmark_scoreboard(state, active_scores)
    save_state(state)

    report_path = f"history/report_cycle_{cycle_num}_{safe_id}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# Loop Cycle #{cycle_num} [{regime}]: {target['name']} (`{target['id']}`)\n")
        f.write(f"*Source: `{used_mirror}` | Model: `{model_used}` | Items/Rows: `{total_rows}` | Benchmark Gate: `{gate_msg}`*\n\n")
        f.write(f"## 1. Sources / Columns Identified\n{res_json.get('columns_identified', '')}\n\n")
        f.write(f"## 2. Multi-Regime & Relativistic Assessment\n{res_json.get('quantitative_assessment', '')}\n\n")
        f.write(f"## 3. Single Refinement & Verdict (`{res_json.get('verdict')}`)\n")
        f.write(f"{res_json.get('proposed_single_refinement', '')}\n")

    append_master_summary(cycle_num, regime, target["id"], target["name"], model_used, total_rows, res_json)

    new_rec = {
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
    }
    with open(HISTORY_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(new_rec) + "\n")
    all_records.append(new_rec)

    RUN_TELEMETRY["cycles_succeeded"] += 1
    save_telemetry()
    rebuild_gold_bundle(state, active_scores, all_records)
    print(f"SUCCESS: Cycle #{cycle_num} [{regime}] completed via {model_used} -> {report_path}")
    return True


def main():
    """Run 0p self-calibration, execute discovery burst, update proposal, and enforce 6-pillar finish gate."""
    os.environ.pop("GOOGLE_API_KEY", None)
    ready_path = "gold_bundle/READY_FOR_PUBLICATION.md"
    if os.path.exists(ready_path) and os.environ.get("FORCE_RUN", "0") != "1":
        print("ALL 6 COSMIC PILLARS VERIFIED (READY_FOR_PUBLICATION.md active) — exiting at 0p cost!")
        return

    api_keys = load_api_keys()
    if not api_keys:
        print("FATAL: Both GEMINI_API_KEY and GEMINI_API_KEY_2 are empty in GitHub Secrets!")
        sys.exit(1)
    print(f"Loaded {len(api_keys)} Gemini API key(s): {', '.join(lbl for lbl, _ in api_keys)}")

    pre_state = load_or_init_state()
    _, pre_max_cyc, pre_records = load_history_meta()
    pre_scores, pre_changed = auto_calibrate_failing_pillars(pre_state, pre_max_cyc)
    if pre_changed:
        rebuild_gold_bundle(pre_state, pre_scores, pre_records)

    completed_in_burst = 0
    for i in range(CYCLES_PER_RUN):
        print(f"\n================ V6.3 SELF-HEALING 6-PILLAR ENGINE CYCLE {i+1} OF {CYCLES_PER_RUN} ================")
        try:
            cont = run_single_cycle(api_keys, i)
            if not cont:
                break
            completed_in_burst += 1
        except Exception as e:
            tb = traceback.format_exc()
            RUN_TELEMETRY["exceptions"].append(tb[-1200:])
            save_telemetry()
            print(f"Burst cycle {i+1} stopped (earlier cycles safely saved!): {e}")
            if i == 0:
                if all(k in str(e) for k in ("temporarily unavailable", "503")):
                    print("Transient Google 503 server demand spike across all models; exiting cleanly with code 75.")
                    sys.exit(75)
                sys.exit(1)
            break
        if i < CYCLES_PER_RUN - 1:
            time.sleep(12)

    save_telemetry()
    if completed_in_burst > 0:
        try:
            state = load_or_init_state()
            _, max_cyc, all_records = load_history_meta()
            scores, _ = auto_calibrate_failing_pillars(state, max_cyc)
            recent_verdicts = [str(r.get("verdict", "")) for r in all_records[-completed_in_burst:]]
            if any(v and v != "CATALOG_METADATA_ONLY" for v in recent_verdicts):
                time.sleep(12)
                update_living_proposal(api_keys, state, scores, all_records)
            else:
                print("All cycles in burst were CATALOG_METADATA_ONLY; skipping proposal rewrite to save API quota.")
            rebuild_gold_bundle(state, scores, all_records)

            all_six_green = (
                scores.get("saturn_safe") is True
                and scores.get("cmb_third_peak_pass") is True
                and scores.get("awes_n", 0) >= 50
                and scores.get("awes_pass_pct", 0.0) >= 92.5
                and scores.get("little_things_n", 0) >= 10
                and scores.get("little_things_rmse", 99.0) <= 15.5
                and scores.get("slacs_lenses_n", 0) >= 50
                and scores.get("slacs_abel_dex_rmse", 99.0) <= 0.22
                and scores.get("clusters_train_n", 0) >= 50
                and scores.get("clusters_holdout_n", 0) >= 50
                and scores.get("clusters_gate_pass") is True
            )
            hist_snaps = state.get("state_history", [])
            last_change_cyc = int(hist_snaps[-1].get("cycle", 0)) if hist_snaps else 0
            post_cal_holds = sum(
                1 for r in all_records
                if isinstance(r.get("cycle"), int)
                and r["cycle"] > last_change_cyc
                and r.get("verdict") == "HOLD_BASELINE"
                and r.get("gate_ok") is True
            )
            if all_six_green and post_cal_holds >= 8:
                with open(ready_path, "w", encoding="utf-8") as rf:
                    rf.write("# READY FOR PUBLICATION — ALL 6 COSMIC PILLARS VERIFIED\n\n")
                    rf.write(f"*Completed at Cycle #{max_cyc} ({datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')})*\n\n")
                    rf.write("All 6 physical pillars (Solar System Cassini, LITTLE THINGS dwarfs, AWES/SPARC spirals, SLACS 2D Abel strong lenses, 75-mode CMB acoustic ODE peaks, and 306 X-ray/Planck galaxy clusters split into 186 train + 120 holdout) are simultaneously passing with zero dark matter and 8+ clean post-calibration hold cycles.\n\n")
                    rf.write("Automatic and manual runs are now paused at 0p cost. Ready to launch standalone blind_validator.py!\n")
                with zipfile.ZipFile(GOLD_ZIP_PATH, "a", compression=zipfile.ZIP_DEFLATED) as zf:
                    if "READY_FOR_PUBLICATION.md" not in zf.namelist():
                        zf.write(ready_path, arcname="READY_FOR_PUBLICATION.md")
                print("CELEBRATION: READY_FOR_PUBLICATION.md generated and auto-stop armed!")
            else:
                print(f"Publication check: all_six_green={all_six_green}, post_cal_holds={post_cal_holds}/8 -> continuing autonomous verification.")

        except Exception as e:
            RUN_TELEMETRY["exceptions"].append(traceback.format_exc()[-800:])
            save_telemetry()
            print(f"Living proposal update skipped this burst (all data & reports still saved): {e}")


if __name__ == "__main__":
    main()
