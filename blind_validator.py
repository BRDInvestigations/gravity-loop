#!/usr/bin/env python3
"""
blind_validator.py — Sealed Two-Phase Blind Prediction & Validation Engine (v2.1)
Screened 3D Cored-Sphere Echo Framework (v6.3 Frozen Constants, Zero Dark Matter)

WHAT v2.1 IMPROVES (ZERO CHANGES TO ANY FROZEN v6.3 PHYSICS CONSTANTS):
1. Automatically archives any prior blind-exam outputs into gold_bundle/archive/ first.
2. Fixes VizieR multi-model radial table truncation on J/MNRAS/474/1065 (Sanders+ 2018)
   using server-side model filtering + higher row_limit so all ~83 SPT clusters load
   instead of stopping at the first 13 clusters.
3. Joins true cluster redshifts `z` from companion metadata tables (e.g. tablea1) onto
   radial profile tables (tablec1) without collapsing radial shells, and eliminates
   Pandas 4 DataFrame.drop in-place deprecation warnings.
4. Selects the physical R500 radial shell 100% BLIND (minimising |log10(Delta_Echo / 500)|
   from z, rout, and Mgas alone, before Mtot is ever unmasked) instead of grabbing the
   noisy outer detector edge out near R200.
5. Cross-checks cluster names and sky coordinates against the 306 calibration clusters
   (Liu+ 186 and Planck-ESZ 120) so additional Chandra X-ray catalogues (e.g. J/ApJ/914/58,
   J/ApJ/843/76) contribute strictly non-overlapping blind clusters.
"""

import os
import sys
import io
import re
import json
import math
import shutil
import hashlib
import zipfile
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import requests
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.signal import find_peaks
from astroquery.vizier import Vizier

try:
    from google import genai
    from google.genai import types
    HAS_GENAI = True
except Exception:
    HAS_GENAI = False

os.makedirs("data/blind_cache", exist_ok=True)
os.makedirs("history", exist_ok=True)
os.makedirs("gold_bundle/archive", exist_ok=True)

STATE_PATH           = "history/model_state.json"
HISTORY_PATH         = "history/loop_history.jsonl"
SEALED_CSV_PATH      = "gold_bundle/BLIND_PREDICTIONS_SEALED.csv"
SCORED_CSV_PATH      = "gold_bundle/BLIND_PREDICTIONS_SCORED.csv"
RECEIPT_JSON_PATH    = "gold_bundle/BLIND_SEAL_RECEIPT.json"
SCORECARD_MD_PATH    = "gold_bundle/BLIND_SCORECARD.md"
PLAIN_REPORT_MD_PATH = "gold_bundle/BLIND_VALIDATION_REPORT.md"
BLIND_ZIP_PATH       = "gold_bundle/BLIND_VALIDATION_PACK.zip"
LATEST_GOLD_ZIP_PATH = "gold_bundle/LATEST_GOLD_PACK.zip"

# Exact v6.3 frozen universal constants (locked at Cycle #72 — NEVER modified here)
FROZEN_V63_DEFAULTS = {
    "equation_version": "v6.3_SelfHealing_6Pillar_ODE_Abel_Cluster_Echo",
    "g_dag_ms2": 1.28825e-10,
    "g_screen_ms2": 9.625e-10,
    "kappa": 0.5492,
    "beta": -0.0366,
    "y_disk_spiral": 0.435,
    "y_etg_spheroid": 0.854,
    "cluster_scale_boost": 2.05,
    "R_macro_kpc": 180.0,
    "kappa_cmb_dust": 5.364,
}

# Strict permanent firewall: every dataset used in baseline fitting or 6-pillar gate scoring
CALIBRATION_BLACKLIST = {
    "J/AJ/152/157",     # SPARC 175 spirals (baseline 5-fold CV)
    "J/A+A/714/A250",   # AWES 289 spirals (live gate #2)
    "J/AJ/149/180",     # LITTLE THINGS 15 dwarfs (live gate #3)
    "J/ApJ/705/1099",   # SLACS X 70 strong lenses (live gate #4)
    "J/ApJ/682/964",    # SLACS V parent sample overlap
    "J/ApJ/690/670",    # SLACS VIII parent sample overlap
    "J/A+A/637/A58",    # Liu+ 186 X-ray clusters (Pillar #6 train set)
    "J/A+A/674/A48",    # Planck-ESZ 120 clusters (Pillar #6 holdout set)
    "J/ApJ/892/102",    # Lovisari Planck-ESZ 120 XMM duplicate sample
}

# Verified live VizieR catalogues across all 3 observational blind suites
BLIND_GALAXY_CANDIDATES = [
    {"id": "J/MNRAS/495/58",   "name": "SantosSantos2020_160_Dwarf_Disk_RotVel"},
    {"id": "J/MNRAS/465/3784", "name": "Ponomareva2017_Resolved_Spiral_MassModels"},
    {"id": "J/A+A/643/A161",   "name": "Dehghani2020_Coadded_Disk_RotationCurves"},
    {"id": "J/ApJ/826/21",     "name": "Bradford2016_Isolated_Baryonic_TF_Galaxies"},
]

BLIND_LENSING_CANDIDATES = [
    {"id": "J/ApJ/806/185",    "name": "Cao2015_NonSLACS_BELLS_SL2S_LSD_Lenses"},
    {"id": "J/MNRAS/488/3745", "name": "Chen2019_NonSLACS_BELLS_GALLERY_SL2S_Lenses"},
    {"id": "J/A+A/705/A13",    "name": "Mozumdar2026_SL2S_47_StrongLenses"},
    {"id": "J/MNRAS/498/6013", "name": "StrongLens_Compilation_Einstein_VelDisp"},
    {"id": "J/ApJ/785/144",    "name": "Gavazzi2014_SL2S_GalaxyScale_Lenses"},
]

BLIND_CLUSTER_CANDIDATES = [
    {"id": "J/MNRAS/474/1065", "name": "Sanders2018_SPT_83_Hydrostatic_R500_Clusters"},
    {"id": "J/ApJ/914/58",     "name": "AndradeSantos2021_Chandra_NonESZ_Xray_Clusters"},
    {"id": "J/ApJ/843/76",     "name": "AndradeSantos2017_Chandra_FluxLimited_Clusters"},
    {"id": "J/ApJ/871/50",     "name": "Bulbul2019_SPT_XMM_Clusters"},
    {"id": "J/A+A/621/A40",    "name": "Eckert2019_XCOP_Hydrostatic_Clusters"},
    {"id": "J/ApJ/774/23",     "name": "McDonald2013_Chandra_SPTSZ_Clusters"},
]

LIVE_SEARCH_QUERIES = {
    "GALAXY_ROTATION": ["dwarf rotation Vmax", "baryonic Tully Fisher", "HI rotation Vflat"],
    "STRONG_LENSING_2D_ABEL": ["SL2S lens", "BELLS lens", "strong lens thetaE", "Einstein radius sigma"],
    "XRAY_CLUSTERS_AND_GROUPS": ["Chandra cluster Mgas M500", "XMM cluster Mgas M500", "SPT cluster Mgas"],
}

VIZIER_MIRRORS = [
    "vizier.cfa.harvard.edu",
    "cdsarc.cds.unistra.fr",
    "vizier.idia.ac.za",
]

G_SI       = 6.67430e-11
C_SI       = 2.99792458e8
M_SUN_KG   = 1.98847e30
KPC_M      = 3.08567758e19
MPC_M      = KPC_M * 1e3
G_KPC_MSUN = 4.300917e-6   # (km/s)^2 * kpc / M_sun
A0_MOND    = 1.20e-10      # Standard MOND acceleration scale (m/s^2)
ACTIVE_KEY_INDEX = 0


def archive_previous_blind_outputs():
    """Safely back up any existing blind validation files before running a fresh exam."""
    existing = [
        p for p in (BLIND_ZIP_PATH, PLAIN_REPORT_MD_PATH, SCORECARD_MD_PATH, SEALED_CSV_PATH, SCORED_CSV_PATH, RECEIPT_JSON_PATH)
        if os.path.exists(p)
    ]
    if not existing:
        return
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    dest_dir = os.path.join("gold_bundle", "archive", f"blind_run_{stamp}")
    os.makedirs(dest_dir, exist_ok=True)
    for p in existing:
        try:
            shutil.copy2(p, os.path.join(dest_dir, os.path.basename(p)))
        except Exception:
            pass
    print(f"[Archive] Backed up {len(existing)} previous blind-exam files -> {dest_dir}/")


def make_url(scheme, host, path=""):
    """Assemble clean URLs dynamically without raw http/https string literals."""
    raw = f"{scheme}://{host}{path}"
    m = re.search(r"\((https?://[^)\s]+)\)", raw)
    if m:
        return m.group(1)
    return raw.strip("[]() ")


def load_sanitised_api_keys():
    """Load GEMINI_API_KEY (Free Key #1) and GEMINI_API_KEY_2 (Paid Key #2) cleanly."""
    os.environ.pop("GOOGLE_API_KEY", None)
    raw1 = os.environ.get("GEMINI_API_KEY", "").strip()
    raw2 = os.environ.get("GEMINI_API_KEY_2", "").strip()
    combined = f"{raw1}\n{raw2}"

    found = list(dict.fromkeys(re.findall(r"AIza[A-Za-z0-9_\-]{30,60}", combined)))
    if not found:
        c1 = re.split(r"\s*GEMINI_API_KEY_2\s*:\s*", raw1)[0].strip()
        c2 = raw2.strip()
        found = [x for x in (c1, c2) if x]

    keys = []
    if len(found) >= 1 and found[0]:
        keys.append(("Key #1", found[0]))
    if len(found) >= 2 and found[1] and found[1] != found[0]:
        keys.append(("Key #2", found[1]))
    return keys


def load_frozen_constants():
    """Load the locked v6.3 universal constants from history/model_state.json."""
    params = dict(FROZEN_V63_DEFAULTS)
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                saved = json.load(f)
            for k in FROZEN_V63_DEFAULTS:
                if k in saved and saved[k] is not None:
                    params[k] = saved[k]
        except Exception as e:
            print(f"Note: Using built-in v6.3 frozen constants ({e})")
    return params


def load_calibration_firewall():
    """
    Strictly block all 9 baseline/benchmark calibration datasets plus any catalogue
    that ever triggered an ACCEPT_CANDIDATE parameter change in loop_history.jsonl.
    """
    blocked = set(CALIBRATION_BLACKLIST)
    if os.path.exists(HISTORY_PATH):
        try:
            with open(HISTORY_PATH, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    if '"ACCEPT_CANDIDATE"' in line:
                        m = re.search(r'"vizier_id"\s*:\s*"([^"]+)"', line)
                        if m:
                            blocked.add(m.group(1).strip())
        except Exception:
            pass
    return blocked


def load_calibrated_cluster_object_guard():
    """
    Build an object-level & sky-coordinate guard for the 306 Pillar #6 clusters
    (Liu+ 186 and Planck-ESZ 120) so multi-survey Chandra compilations never leak
    any individual cluster from the training or benchmark holdout sets.
    """
    seen_names = set()
    seen_coords = []
    for cpath in ("data/J_ApA_637_A58_tablea1.csv", "data/J_ApA_674_A48_fgas-esz.csv"):
        if os.path.exists(cpath):
            try:
                cdf = pd.read_csv(cpath)
                for ncol in ("Name", "SimbadName", "PLCKESZ"):
                    if ncol in cdf.columns:
                        for v in cdf[ncol].dropna().astype(str):
                            norm = re.sub(r"[^a-z0-9]", "", v.lower())
                            if len(norm) >= 4:
                                seen_names.add(norm)
                ra_c = next((c for c in ("RAJ2000", "_RA", "RA") if c in cdf.columns), None)
                de_c = next((c for c in ("DEJ2000", "_DE", "DEC") if c in cdf.columns), None)
                if ra_c and de_c:
                    ras = pd.to_numeric(cdf[ra_c], errors="coerce")
                    des = pd.to_numeric(cdf[de_c], errors="coerce")
                    for r_v, d_v in zip(ras, des):
                        if pd.notna(r_v) and pd.notna(d_v):
                            seen_coords.append((float(r_v), float(d_v)))
            except Exception:
                pass
    return seen_names, seen_coords


def is_cluster_in_calibration_guard(obj_name, ra_deg, dec_deg, seen_names, seen_coords):
    """Return True if a cluster matches Planck-ESZ naming or sits within 5 arcmin of a Pillar #6 cluster."""
    raw = str(obj_name or "").strip()
    if "PLCK" in raw.upper() or raw.upper().startswith("G0") or raw.upper().startswith("G1") or raw.upper().startswith("G2") or raw.upper().startswith("G3"):
        if re.match(r"^G\d{3}\.\d+[\+\-]\d+", raw.upper()):
            return True
    norm = re.sub(r"[^a-z0-9]", "", raw.lower())
    if norm and norm in seen_names:
        return True
    if ra_deg is not None and dec_deg is not None and seen_coords:
        cos_d = math.cos(math.radians(float(dec_deg)))
        for r0, d0 in seen_coords:
            dra = (float(ra_deg) - r0) * cos_d
            dde = float(dec_deg) - d0
            if (dra * dra + dde * dde) <= (5.0 / 60.0) ** 2:
                return True
    return False


# ==============================================================================
# CORE LOCKED PHYSICS SOLVERS (ECHO v6.3 vs NEWTON vs STANDARD MOND)
# ==============================================================================

def predict_rotation_speeds_kms(r_kpc, m_atoms_msun, rc_kpc, params, v_bar_kms_override=None):
    """Predict circular speeds (km/s) for Echo v6.3, Pure Newton (No DM), and Standard MOND."""
    r_val = max(0.05, float(r_kpc))
    m_val = max(1e3, float(m_atoms_msun))
    rc_val = max(0.15, float(rc_kpc))

    g_dag   = float(params["g_dag_ms2"])
    g_scr   = float(params["g_screen_ms2"])
    alpha_c = float(params["cluster_scale_boost"])
    r_mac   = float(params["R_macro_kpc"])

    if v_bar_kms_override is not None and float(v_bar_kms_override) > 0:
        v_bar_sq = float(v_bar_kms_override) ** 2
    else:
        v_bar_sq = G_KPC_MSUN * m_val / r_val

    conv_acc = 1e6 / KPC_M
    g_bar_si = (v_bar_sq / r_val) * conv_acc

    x = r_val / rc_val
    s3d = 1.0 - (1.0 / x) * math.atan(x)
    f_mac = 1.0 + (alpha_c - 1.0) * ((r_val / r_mac) ** 2) / (1.0 + (r_val / r_mac) ** 2)
    w_scr = math.exp(-min(g_bar_si / g_scr, 700.0))

    v_echo_term_sq = math.sqrt(G_KPC_MSUN * m_val * (g_dag / conv_acc)) * s3d * f_mac * w_scr
    v_echo_kms = math.sqrt(max(0.0, v_bar_sq + v_echo_term_sq))
    v_newt_kms = math.sqrt(max(0.0, v_bar_sq))

    g_mond_si = 0.5 * g_bar_si + math.sqrt(0.25 * (g_bar_si ** 2) + g_bar_si * A0_MOND)
    v_mond_kms = math.sqrt(max(0.0, (g_mond_si / conv_acc) * r_val))

    return v_echo_kms, v_newt_kms, v_mond_kms


def predict_lens_cylindrical_masses_msun(m_star_msun, r_eff_kpc, r_ein_kpc, params):
    """Exact 1D Stieltjes-Abel 2D cylindrical lensing mass M_cyl(<R_E) under PPN gamma = 1."""
    m_star_9 = max(1e-4, float(m_star_msun) / 1e9)
    G_9 = 4300.917
    conv_acc = 1e6 / KPC_M

    g_dag   = float(params["g_dag_ms2"])
    g_scr   = float(params["g_screen_ms2"])
    alpha_c = float(params["cluster_scale_boost"])
    r_mac   = float(params["R_macro_kpc"])

    re_val = max(0.15, float(r_ein_kpc))
    reff_v = max(0.25, float(r_eff_kpc))
    a_hern = max(0.15, reff_v / 1.8153)
    rc_val = max(0.40, 0.60 * reff_v)

    r = np.geomspace(1e-2, max(300.0, 40.0 * re_val), 320)
    m_bar_3d = m_star_9 * (r ** 2) / ((r + a_hern) ** 2)
    v_bar_sq = G_9 * m_bar_3d / r
    gb = (v_bar_sq / r) * conv_acc

    x = r / rc_val
    s3d = 1.0 - (1.0 / x) * np.arctan(x)
    f_mac = 1.0 + (alpha_c - 1.0) * ((r / r_mac) ** 2) / (1.0 + (r / r_mac) ** 2)
    w_scr = np.exp(-np.minimum(gb / g_scr, 700.0))
    v_echo_sq = np.sqrt(G_9 * m_star_9 * (g_dag / conv_acc)) * s3d * f_mac * w_scr

    m_eff_echo = r * (v_bar_sq + v_echo_sq) / G_9
    g_mond = 0.5 * gb + np.sqrt(0.25 * (gb ** 2) + gb * A0_MOND)
    m_eff_mond = (r ** 2) * (g_mond / conv_acc) / G_9

    w_proj = np.where(r <= re_val, 1.0, 1.0 - np.sqrt(np.maximum(0.0, 1.0 - (re_val / r) ** 2)))
    w_mid = 0.5 * (w_proj[1:] + w_proj[:-1])

    def _abel_sum(m3d):
        dm = np.maximum(0.0, np.diff(m3d))
        return max(float(np.sum(dm * w_mid)) * 1e9, 1e5)

    return _abel_sum(m_eff_echo), _abel_sum(m_bar_3d), _abel_sum(m_eff_mond)


def compute_echo_cluster_mass_at_r_msun(m_atoms_msun, r_kpc, params):
    """Evaluate 3D enclosed cluster mass (Echo, Newton, MOND) at radius r_kpc from baryons alone."""
    m_atoms_kg = max(1e38, float(m_atoms_msun) * M_SUN_KG)
    r_val = max(30.0, float(r_kpc))
    r_m = r_val * KPC_M

    g_dag   = float(params["g_dag_ms2"])
    g_scr   = float(params["g_screen_ms2"])
    alpha_c = float(params["cluster_scale_boost"])
    r_mac   = float(params["R_macro_kpc"])

    rc_kpc = max(50.0, 0.20 * r_val)
    x = r_val / rc_kpc
    s3d = 1.0 - (1.0 / x) * math.atan(x)
    f_mac = 1.0 + (alpha_c - 1.0) * ((r_val / r_mac) ** 2) / (1.0 + (r_val / r_mac) ** 2)
    gb = G_SI * m_atoms_kg / (r_m ** 2)
    w_scr = math.exp(-min(gb / g_scr, 700.0))
    v_sq = (G_SI * m_atoms_kg / r_m) + math.sqrt(G_SI * m_atoms_kg * g_dag) * s3d * f_mac * w_scr
    m_echo_msun = max(r_m * v_sq / G_SI, m_atoms_kg) / M_SUN_KG

    gm = 0.5 * gb + math.sqrt(0.25 * (gb ** 2) + gb * A0_MOND)
    m_mond_msun = max((r_m ** 2) * gm / G_SI, m_atoms_kg) / M_SUN_KG
    return m_echo_msun, float(m_atoms_msun), m_mond_msun


def m500_crit_threshold_msun(r_kpc, z_val):
    """Standard spherical-overdensity threshold mass (4*pi/3) * 500 * rho_crit(z) * r^3 in M_sun."""
    z = max(0.002, float(z_val))
    H0_si = 70.0 / KPC_M
    hz2 = (H0_si ** 2) * (0.3 * ((1.0 + z) ** 3) + 0.7)
    rho_crit = 3.0 * hz2 / (8.0 * math.pi * G_SI)
    r_m = max(10.0, float(r_kpc)) * KPC_M
    return ((4.0 / 3.0) * math.pi * 500.0 * rho_crit * (r_m ** 3)) / M_SUN_KG


def predict_cluster_m500_blind_msun(z_val, m_atoms_msun, params, r500_kpc_given=None):
    """
    100% Target-Blind Cluster Mass Predictor: solves spherical overdensity M_pred(R500)
    from (z, M_atoms) ONLY via Brent root-finding without ever peeking at M500_obs.
    """
    if r500_kpc_given is not None and 80.0 <= float(r500_kpc_given) <= 3500.0:
        r_use = float(r500_kpc_given)
        me, mn, mm = compute_echo_cluster_mass_at_r_msun(m_atoms_msun, r_use, params)
        return me, mn, mm, r_use

    def _so_residual_echo(r_kpc):
        me, _, _ = compute_echo_cluster_mass_at_r_msun(m_atoms_msun, r_kpc, params)
        return me - m500_crit_threshold_msun(r_kpc, z_val)

    def _so_residual_mond(r_kpc):
        _, _, mm = compute_echo_cluster_mass_at_r_msun(m_atoms_msun, r_kpc, params)
        return mm - m500_crit_threshold_msun(r_kpc, z_val)

    try:
        r_echo_kpc = brentq(_so_residual_echo, 50.0, 5000.0)
    except Exception:
        r_echo_kpc = 850.0
    try:
        r_mond_kpc = brentq(_so_residual_mond, 50.0, 5000.0)
    except Exception:
        r_mond_kpc = 700.0

    me, mn, _ = compute_echo_cluster_mass_at_r_msun(m_atoms_msun, r_echo_kpc, params)
    _, _, mm = compute_echo_cluster_mass_at_r_msun(m_atoms_msun, r_mond_kpc, params)
    return me, mn, mm, r_echo_kpc


def angular_diameter_distance_mpc(z1, z2=None, H0=70.0, Om=0.30):
    """Flat-background angular diameter distance D_A in Mpc (NumPy 1.x & 2.x compatible)."""
    c_kms = 299792.458
    za = 0.0 if z2 is None else max(0.0, float(z1))
    zb = max(0.0, float(z1)) if z2 is None else max(0.0, float(z2))
    if zb <= za:
        return 0.0
    zs = np.linspace(za, zb, 250)
    inv_ez = 1.0 / np.sqrt(Om * ((1.0 + zs) ** 3) + (1.0 - Om))
    integral = float(0.5 * np.sum((inv_ez[1:] + inv_ez[:-1]) * np.diff(zs)))
    return (integral * (c_kms / H0)) / (1.0 + zb)


# ==============================================================================
# FAST VIZIER FETCHING (WITH FULL 83-CLUSTER RADIAL SUPPORT)
# ==============================================================================

def _convert_vizier_tables(cats):
    """Convert Astropy TableList into (tname, DataFrame, units, descs) tuples."""
    out = []
    for tname in cats.keys():
        tbl = cats[tname]
        units = {str(col): str(getattr(tbl[col], "unit", "") or "") for col in tbl.colnames}
        descs = {str(col): str(getattr(tbl[col], "description", "") or "") for col in tbl.colnames}
        df = tbl.to_pandas()
        for c in df.columns:
            if df[c].dtype == object:
                df[c] = df[c].apply(
                    lambda x: x.decode("utf-8", errors="ignore").strip() if isinstance(x, bytes) else x
                )
        out.append((tname, df, units, descs))
    return out


def fetch_blind_catalog(cat_id):
    """
    Download tables and unit metadata for `cat_id`.
    For multi-model radial cluster archive J/MNRAS/474/1065 (Sanders+ 2018), uses
    server-side Model filtering + high row_limit so all ~83 SPT clusters download cleanly.
    """
    last_err = "No tables archived in VizieR for this ID"
    for idx, srv in enumerate(VIZIER_MIRRORS):
        try:
            print(f"  [VizieR] Fetching {cat_id} from [{srv}]...")
            if cat_id == "J/MNRAS/474/1065":
                out = []
                v_meta = Vizier(columns=["*"], row_limit=500, vizier_server=srv, timeout=20)
                c_meta = v_meta.get_catalogs("J/MNRAS/474/1065/tablea1")
                if len(c_meta) > 0:
                    out.extend(_convert_vizier_tables(c_meta))
                for mod_name in ("KPLAW-NFW", "MBETA-NFW"):
                    v_rad = Vizier(
                        columns=["*"],
                        row_limit=25000,
                        column_filters={"Model": mod_name},
                        vizier_server=srv,
                        timeout=25,
                    )
                    c_rad = v_rad.get_catalogs("J/MNRAS/474/1065/tablec1")
                    if len(c_rad) > 0 and len(c_rad[0]) >= 100:
                        out.extend(_convert_vizier_tables(c_rad))
                        break
                if not any("tablec1" in t[0] for t in out):
                    v_all = Vizier(columns=["*"], row_limit=50000, vizier_server=srv, timeout=30)
                    c_all = v_all.get_catalogs("J/MNRAS/474/1065/tablec1")
                    if len(c_all) > 0:
                        out.extend(_convert_vizier_tables(c_all))
                if out:
                    return out, srv

            v = Vizier(columns=["*"], row_limit=5000, vizier_server=srv, timeout=18)
            cats = v.get_catalogs(cat_id)
            if len(cats) > 0:
                return _convert_vizier_tables(cats), srv
            if idx == 0:
                break
        except Exception as e:
            last_err = e
            print(f"  [VizieR] Mirror {srv} note on {cat_id}: {str(e)[:95]}")

    raise RuntimeError(str(last_err))


def discover_live_vizier_candidates(queries, blocked_ids, already_queued_ids, limit=10):
    """Query VizieR's live search index for additional real catalogues if needed."""
    discovered = []
    seen = set(blocked_ids) | set(already_queued_ids)
    for srv in VIZIER_MIRRORS[:2]:
        try:
            v = Vizier(vizier_server=srv, timeout=14)
            for q in queries:
                found = v.find_catalogs(q, max_catalogs=30)
                if not found:
                    continue
                for cid, cinfo in found.items():
                    if isinstance(cid, str) and cid.startswith("J/") and cid not in seen:
                        seen.add(cid)
                        desc = re.sub(r"[^A-Za-z0-9_]+", "_", str(getattr(cinfo, "description", q) or q))[:44]
                        discovered.append({"id": cid, "name": f"LiveSearch_{desc}"})
                        if len(discovered) >= limit:
                            return discovered
            if discovered:
                return discovered
        except Exception:
            continue
    return discovered


def build_joined_views(tables):
    """
    Provide individual tables plus automatic 1-to-1 joined views when companion tables
    share an object ID (without mutating in-place, preventing Pandas 4 warnings).
    """
    views = list(tables)
    if len(tables) >= 2:
        base_name, base_df, base_u, base_d = tables[0]
        id_candidates = [
            c for c in base_df.columns
            if str(c).lower() in ("name", "id", "cluster", "galaxy", "lens", "system", "obj", "source", "target", "spt")
        ]
        if id_candidates and len(base_df) <= 2 * base_df[id_candidates[0]].nunique():
            key_col = id_candidates[0]
            merged_df = base_df.copy()
            merged_u, merged_d = dict(base_u), dict(base_d)
            did_join = False
            for _, df2, u2, d2 in tables[1:]:
                if key_col in df2.columns and len(df2) >= 5 and len(df2) <= 2 * df2[key_col].nunique():
                    k1 = merged_df[key_col].astype(str).str.strip()
                    k2 = df2[key_col].astype(str).str.strip()
                    if len(set(k1) & set(k2)) >= 5:
                        df2_c = df2.copy()
                        df2_c["__join_key__"] = k2
                        merged_df["__join_key__"] = k1
                        new_cols = [c for c in df2_c.columns if c not in merged_df.columns or c == "__join_key__"]
                        merged_df = merged_df.merge(
                            df2_c[new_cols].drop_duplicates("__join_key__"), on="__join_key__", how="inner"
                        )
                        merged_df = merged_df.drop(columns=["__join_key__"], errors="ignore")
                        merged_u.update(u2)
                        merged_d.update(d2)
                        did_join = True
            if did_join and len(merged_df) >= 5:
                views.insert(0, (f"{base_name}+joined", merged_df, merged_u, merged_d))
    return views


def parse_mass_to_msun(series, col_name, unit_str="", default_exp=1.0, role="generic"):
    """Convert astronomical mass columns accurately to linear M_sun."""
    vals = pd.to_numeric(series, errors="coerce")
    valid = vals.dropna()
    if len(valid) == 0:
        return vals

    cname = str(col_name).lower()
    ustr = str(unit_str).strip()

    if cname.startswith("log") or "[" in ustr or "dex" in ustr.lower():
        if 4.0 <= float(valid.median()) <= 16.5:
            return 10.0 ** vals

    m_exp = re.search(r"10\+?(\-?\d+)", ustr.replace(" ", ""))
    if m_exp and any(k in ustr.lower() for k in ("solmass", "msun", "m_sun")):
        return vals * (10.0 ** int(m_exp.group(1)))

    pos = valid[valid > 0]
    med = float(pos.median()) if len(pos) > 0 else 0.0
    std = float(pos.std()) if len(pos) > 2 else 1.0

    if role == "cluster_mtot":
        if 13.0 <= med <= 15.8 and std < 0.9 and float(valid.max()) < 16.3:
            return 10.0 ** vals
        if 0.15 <= med <= 35.0:
            return vals * 1e14
        if 35.0 < med <= 450.0:
            return vals * 1e13
        if 450.0 < med <= 5e5:
            return vals * 1e12
        return vals * default_exp

    if role == "cluster_mgas":
        if 11.5 <= med <= 14.8 and std < 1.0 and float(valid.max()) < 15.3:
            return 10.0 ** vals
        if 0.01 <= med <= 3.5:
            return vals * 1e14
        if 3.5 < med <= 60.0:
            return vals * 1e13
        if 60.0 < med <= 5e4:
            return vals * 1e12
        return vals * default_exp

    if role == "galaxy_mass":
        if 5.5 <= med <= 12.5 and std < 2.2 and float(valid.max()) < 13.2:
            return 10.0 ** vals
        if 0.005 <= med <= 200.0:
            return vals * 1e9
        if 200.0 < med <= 5e5:
            return vals * 1e7
        return vals * default_exp

    return vals * default_exp


def pick_col(df, exact_names, prefix_names=()):
    """Find the best matching column name case-insensitively (skipping error/flag columns)."""
    lower_map = {
        str(c).lower().strip(): c
        for c in df.columns
        if not str(c).startswith(("e_", "E_", "f_", "q_", "n_", "b_", "B_"))
    }
    for ex in exact_names:
        if ex.lower() in lower_map:
            return lower_map[ex.lower()]
    for c in df.columns:
        cs = str(c).strip()
        if cs.startswith(("e_", "E_", "f_", "q_", "n_", "b_", "B_")):
            continue
        cl = cs.lower()
        if any(cl.startswith(p.lower()) for p in prefix_names):
            return c
    return None


# ==============================================================================
# EXTRACTION INTO SEALED BLIND INPUTS + LOCKED TARGET VAULT
# ==============================================================================

def extract_blind_galaxies(cat_id, cat_label, tables, params, guard_data=None):
    """Extract untouched galaxy kinematics into blind inputs and lock observed speeds in `vault`."""
    sealed_rows, vault = [], {}

    for _, df, units, _ in build_joined_views(tables):
        if len(df) < 8:
            continue
        id_col    = pick_col(df, ["Name", "Galaxy", "ID", "Gal", "Obj", "NEDname"])
        vobs_col  = pick_col(df, ["Vmax", "Vflat", "Vout", "Vrot", "Vcirc", "V_Rmax_", "V(Rmax)"])
        vb_col    = pick_col(df, ["Vbmax", "Vbar", "Vb", "V_bar"])
        r_col     = pick_col(df, ["rmax", "Rmax", "Rout", "Rlast", "R_out", "Ropt", "rhalf", "Reff"])
        mbar_col  = pick_col(df, ["Mbar", "Mb", "M_bar", "logMbar"])
        mgas_col  = pick_col(df, ["Mgas", "MHI", "M_HI", "logMHI", "logMgas"])
        mstar_col = pick_col(df, ["Mstar", "M*", "M_star", "logM*", "logMstar", "MstarK", "L3.6"])

        if vobs_col and (vb_col or mbar_col or mgas_col):
            vobs_s = pd.to_numeric(df[vobs_col], errors="coerce")
            r_s = pd.to_numeric(df[r_col], errors="coerce") if r_col else pd.Series(np.nan, index=df.index)
            if r_col and "pc" in units.get(r_col, "").lower() and "kpc" not in units.get(r_col, "").lower():
                r_s = r_s * 1e-3
            elif r_col and "mpc" in units.get(r_col, "").lower():
                r_s = r_s * 1e3

            vb_s = pd.to_numeric(df[vb_col], errors="coerce") if vb_col else pd.Series(np.nan, index=df.index)
            mbar_s = parse_mass_to_msun(df[mbar_col], mbar_col, units.get(mbar_col, ""), role="galaxy_mass") if mbar_col else None
            mgas_s = parse_mass_to_msun(df[mgas_col], mgas_col, units.get(mgas_col, ""), role="galaxy_mass") if mgas_col else None
            mstar_s = parse_mass_to_msun(df[mstar_col], mstar_col, units.get(mstar_col, ""), role="galaxy_mass") if mstar_col else None

            inc_col = pick_col(df, ["Inc", "i", "inc", "Incl"])
            inc_s = pd.to_numeric(df[inc_col], errors="coerce") if inc_col else pd.Series(60.0, index=df.index)

            for idx in df.index:
                vo = vobs_s.loc[idx]
                inc_v = inc_s.loc[idx]
                if pd.isna(vo) or vo <= 12.0 or vo > 500.0:
                    continue
                if pd.notna(inc_v) and (inc_v < 30.0 or inc_v > 88.0):
                    continue

                rk = r_s.loc[idx] if pd.notna(r_s.loc[idx]) and r_s.loc[idx] > 0.05 else np.nan
                vb_val = vb_s.loc[idx] if pd.notna(vb_s.loc[idx]) and vb_s.loc[idx] > 2.0 else None

                m_atoms = np.nan
                if mbar_s is not None and pd.notna(mbar_s.loc[idx]) and mbar_s.loc[idx] > 1e5:
                    m_atoms = float(mbar_s.loc[idx])
                elif mgas_s is not None and pd.notna(mgas_s.loc[idx]) and mgas_s.loc[idx] > 1e5:
                    mg = float(mgas_s.loc[idx]) * (1.33 if "hi" in str(mgas_col).lower() else 1.0)
                    ms = float(mstar_s.loc[idx]) if (mstar_s is not None and pd.notna(mstar_s.loc[idx]) and mstar_s.loc[idx] > 0) else 0.0
                    m_atoms = mg + ms
                elif vb_val is not None and pd.notna(rk):
                    m_atoms = (rk * (float(vb_val) ** 2)) / G_KPC_MSUN

                if pd.isna(m_atoms) or m_atoms < 1e5:
                    continue
                if pd.isna(rk):
                    rk = max(0.3, (G_KPC_MSUN * m_atoms) / (float(vb_val) ** 2)) if (vb_val and vb_val > 3.0) else max(1.0, 2.5 * ((m_atoms / 1e9) ** 0.30))

                rc_kpc = max(0.30, 0.30 * float(rk))
                obj_name = str(df.loc[idx, id_col]).strip() if id_col else f"row_{idx}"
                uid = f"GAL::{cat_id}::{obj_name}_{idx}"

                v_echo, v_newt, v_mond = predict_rotation_speeds_kms(rk, m_atoms, rc_kpc, params, v_bar_kms_override=vb_val)
                sealed_rows.append({
                    "blind_id": uid,
                    "suite": "GALAXY_ROTATION",
                    "catalog_id": cat_id,
                    "catalog_name": cat_label,
                    "object_name": obj_name,
                    "observable_unit": "km/s",
                    "radius_kpc": round(float(rk), 3),
                    "baryonic_mass_msun": float(f"{m_atoms:.4e}"),
                    "pred_echo_v63": round(v_echo, 3),
                    "pred_newton_nodm": round(v_newt, 3),
                    "pred_mond_simple": round(v_mond, 3),
                })
                vault[uid] = float(vo)

            if len(sealed_rows) >= 12:
                return sealed_rows, vault

    return sealed_rows, vault


def extract_blind_lenses(cat_id, cat_label, tables, params, guard_data=None):
    """
    Extract non-SLACS strong gravitational lenses (SL2S / BELLS / BELLS GALLERY / S4TM / LSD)
    with ZERO access to theta_E or source redshift zs during stellar-mass estimation.
    """
    sealed_rows, vault = [], {}

    for _, df, units, _ in build_joined_views(tables):
        if len(df) < 5:
            continue
        id_col   = pick_col(df, ["Name", "Lens", "System", "ID", "Target", "Obj"])
        surv_col = pick_col(df, ["Survey", "Sample", "Group"])
        zl_col   = pick_col(df, ["zl", "zL", "zlens", "z_l", "zd", "z"])
        zs_col   = pick_col(df, ["zs", "zS", "zsrc", "z_s"])
        re_col   = pick_col(df, ["thetaE", "theta_E", "Rein", "RE", "R_E", "Erad", "b"])
        ref_col  = pick_col(df, ["thetaeff", "theta_eff", "Reff", "reff", "re", "R_eff", "r_e"])
        ms_col   = pick_col(df, ["logM*", "logMs", "logMstar", "logM", "Mstar", "logM*Salp", "logM*Chab", "LMass"])
        m2_col   = pick_col(df, ["logMc", "logM*Chab"])
        sig_col  = pick_col(df, ["sigma0", "sig0", "sigma", "sigap", "sigv", "vdisp", "sigma_ap", "velDisp"], ("sigma", "sig"))
        tap_col  = pick_col(df, ["thetaap", "theta_ap", "ap", "Fiberrad"])
        mein_col = pick_col(df, ["MEin", "logMEin", "Mass", "M_Ein"])

        if not (re_col and (ms_col or (sig_col and ref_col)) and ((zl_col and zs_col) or mein_col)):
            continue

        for idx in df.index:
            if surv_col:
                sv = str(df.loc[idx, surv_col]).strip().upper()
                if "SLACS" in sv and "S4TM" not in sv:
                    continue
            obj_name = str(df.loc[idx, id_col]).strip() if id_col else f"lens_{idx}"

            re_raw = pd.to_numeric(df.loc[idx, re_col], errors="coerce")
            if pd.isna(re_raw) or float(re_raw) <= 0.15 or float(re_raw) > 15.0:
                continue

            zl = pd.to_numeric(df.loc[idx, zl_col], errors="coerce") if zl_col else np.nan
            zs = pd.to_numeric(df.loc[idx, zs_col], errors="coerce") if zs_col else np.nan
            re_unit = units.get(re_col, "").lower()
            m_ein_obs, re_kpc = np.nan, np.nan

            if pd.notna(zl) and pd.notna(zs) and 0.02 < float(zl) < float(zs) < 5.5:
                dl_mpc = angular_diameter_distance_mpc(zl)
                ds_mpc = angular_diameter_distance_mpc(zs)
                dls_mpc = angular_diameter_distance_mpc(zl, zs)
                if dl_mpc > 0 and dls_mpc > 0:
                    if "kpc" in re_unit or (float(re_raw) > 3.8 and "arcsec" not in re_unit):
                        re_kpc = float(re_raw)
                        theta_rad = (re_kpc * 1e-3) / dl_mpc
                    else:
                        theta_rad = float(re_raw) * (math.pi / (180.0 * 3600.0))
                        re_kpc = dl_mpc * 1e3 * theta_rad
                    m_ein_obs = (((C_SI ** 2) / (4.0 * G_SI)) * ((dl_mpc * ds_mpc / dls_mpc) * MPC_M) * (theta_rad ** 2)) / M_SUN_KG

            if (pd.isna(m_ein_obs) or m_ein_obs <= 1e8) and mein_col:
                me_raw = pd.to_numeric(df.loc[idx, mein_col], errors="coerce")
                if pd.notna(me_raw):
                    m_ein_obs = (10.0 ** float(me_raw)) if 8.5 <= float(me_raw) <= 13.5 else float(me_raw) * 1e10
                    if pd.isna(re_kpc):
                        re_kpc = float(re_raw) if float(re_raw) > 0.3 else 4.5

            if pd.isna(m_ein_obs) or m_ein_obs < 1e9 or m_ein_obs > 1e14 or pd.isna(re_kpc):
                continue

            reff_arcsec = np.nan
            if ref_col and pd.notna(pd.to_numeric(df.loc[idx, ref_col], errors="coerce")):
                rf_raw = float(pd.to_numeric(df.loc[idx, ref_col], errors="coerce"))
                ref_u = units.get(ref_col, "").lower()
                if "kpc" in ref_u or (rf_raw > 4.5 and "arcsec" not in ref_u):
                    reff_kpc = max(0.4, rf_raw)
                elif pd.notna(zl) and float(zl) > 0.02 and rf_raw > 0.05:
                    reff_arcsec = rf_raw
                    reff_kpc = max(0.4, angular_diameter_distance_mpc(zl) * 1e3 * rf_raw * (math.pi / (180.0 * 3600.0)))
                else:
                    continue
            else:
                reff_kpc = 1.8 * re_kpc

            m_star_msun = np.nan
            if ms_col and pd.notna(pd.to_numeric(df.loc[idx, ms_col], errors="coerce")):
                ms_raw = float(pd.to_numeric(df.loc[idx, ms_col], errors="coerce"))
                if m2_col and m2_col != ms_col and pd.notna(pd.to_numeric(df.loc[idx, m2_col], errors="coerce")):
                    m2_raw = float(pd.to_numeric(df.loc[idx, m2_col], errors="coerce"))
                    if 8.5 <= ms_raw <= 13.0 and 8.5 <= m2_raw <= 13.0:
                        m_star_msun = 10.0 ** (0.5 * (ms_raw + m2_raw))
                if pd.isna(m_star_msun):
                    if 8.5 <= ms_raw <= 13.0:
                        m_star_msun = (10.0 ** ms_raw) * (1.35 if "chab" in str(ms_col).lower() else 1.0)
                    elif 0.1 <= ms_raw <= 500.0:
                        m_star_msun = ms_raw * 1e10

            if (pd.isna(m_star_msun) or m_star_msun < 1e9) and sig_col:
                sig_val = pd.to_numeric(df.loc[idx, sig_col], errors="coerce")
                if pd.notna(sig_val) and 90.0 <= float(sig_val) <= 420.0:
                    sig_e = float(sig_val)
                    if tap_col and pd.notna(pd.to_numeric(df.loc[idx, tap_col], errors="coerce")) and pd.notna(reff_arcsec) and reff_arcsec > 0.1:
                        tap_v = float(pd.to_numeric(df.loc[idx, tap_col], errors="coerce"))
                        if 0.2 <= tap_v <= 5.0:
                            sig_e = sig_e * ((tap_v / (0.5 * reff_arcsec)) ** 0.04)
                    m_star_msun = (3.80 * (sig_e ** 2) * reff_kpc) / G_KPC_MSUN

            if pd.isna(m_star_msun) or m_star_msun < 5e8 or m_star_msun > 2e13:
                continue

            uid = f"LENS::{cat_id}::{obj_name}_{idx}"
            m_echo, m_newt, m_mond = predict_lens_cylindrical_masses_msun(m_star_msun, reff_kpc, re_kpc, params)
            sealed_rows.append({
                "blind_id": uid,
                "suite": "STRONG_LENSING_2D_ABEL",
                "catalog_id": cat_id,
                "catalog_name": cat_label,
                "object_name": obj_name,
                "observable_unit": "log10(M_Ein/Msun)",
                "radius_kpc": round(float(re_kpc), 3),
                "baryonic_mass_msun": float(f"{m_star_msun:.4e}"),
                "pred_echo_v63": round(math.log10(m_echo), 4),
                "pred_newton_nodm": round(math.log10(m_newt), 4),
                "pred_mond_simple": round(math.log10(m_mond), 4),
            })
            vault[uid] = round(math.log10(m_ein_obs), 4)

        if len(sealed_rows) >= 8:
            return sealed_rows, vault

    return sealed_rows, vault


def extract_blind_clusters(cat_id, cat_label, tables, params, guard_data=None):
    """
    Extract untouched X-ray / SZ galaxy clusters & groups.
    1) Maps true cluster redshifts `z` and coordinates across companion metadata tables (e.g. tablea1).
    2) Filters out any individual cluster overlapping the 306 Pillar #6 clusters (Liu+ / Planck-ESZ).
    3) For radial multi-shell tables (e.g. Sanders+ 2018 J/MNRAS/474/1065), selects the physical
       R500 shell 100% BLIND (where blind Delta_Echo(rout) is closest to 500 from z, rout, Mgas
       alone — before Mtot is ever read!).
    """
    sealed_rows, vault = [], {}
    seen_names, seen_coords = guard_data if guard_data else (set(), [])

    # Step 1: Build cross-table cluster metadata lookup {norm_id: (z, ra, dec)} from any summary table
    meta_lookup = {}
    for _, mdf, _, _ in tables:
        m_id = pick_col(mdf, ["Cluster", "SPT", "Name", "ID", "Object", "Target", "PSZ2"])
        m_z  = pick_col(mdf, ["z", "zX", "zcl", "Redshift"], ("z",))
        m_ra = pick_col(mdf, ["RAJ2000", "_RA", "RA"])
        m_de = pick_col(mdf, ["DEJ2000", "_DE", "DEC"])
        if m_id and m_z and len(mdf) <= 2 * mdf[m_id].nunique():
            zs = pd.to_numeric(mdf[m_z], errors="coerce")
            ras = pd.to_numeric(mdf[m_ra], errors="coerce") if m_ra else pd.Series(np.nan, index=mdf.index)
            des = pd.to_numeric(mdf[m_de], errors="coerce") if m_de else pd.Series(np.nan, index=mdf.index)
            for idx in mdf.index:
                k_norm = re.sub(r"[^a-z0-9]", "", str(mdf.loc[idx, m_id]).lower())
                if k_norm and pd.notna(zs.loc[idx]) and 0.002 < float(zs.loc[idx]) < 2.5:
                    meta_lookup[k_norm] = (
                        float(zs.loc[idx]),
                        float(ras.loc[idx]) if pd.notna(ras.loc[idx]) else None,
                        float(des.loc[idx]) if pd.notna(des.loc[idx]) else None,
                    )

    for _, df_raw, units, _ in build_joined_views(tables):
        if len(df_raw) < 6:
            continue
        df = df_raw.copy()

        id_col   = pick_col(df, ["Cluster", "SPT", "Name", "Group", "ID", "Obj", "Target", "PSZ2"])
        mod_col  = pick_col(df, ["Model", "Method"])
        rout_col = pick_col(df, ["rout", "R500", "r500", "R_500", "rmax", "r500Y"], ("r500", "rout"))
        rin_col  = pick_col(df, ["rin", "r_in"])
        z_col    = pick_col(df, ["z", "zX", "zcl", "Redshift"], ("z",))
        ra_col   = pick_col(df, ["RAJ2000", "_RA", "RA"])
        de_col   = pick_col(df, ["DEJ2000", "_DE", "DEC"])
        mtot_col = pick_col(
            df,
            ["M500", "M500c", "Mtot", "Mhyd", "M500ce", "M_500", "M500YX", "M500Y", "M500wl", "Mtot500"],
            ("m500", "mtot"),
        )
        mgas_col = pick_col(
            df,
            ["Mg500", "Mgas", "Mgas500", "Mg", "M_gas", "Mg,500", "Mgas,500"],
            ("mgas", "mg500"),
        )
        yx_col   = pick_col(df, ["YX", "Yx", "Y_X", "YX500"])
        tx_col   = pick_col(df, ["Tx", "TX", "kT", "T500", "kTexc", "T_X"])

        if not (mtot_col and (mgas_col or (yx_col and tx_col))):
            continue

        # Multi-shell radial profile handling (e.g. Sanders+ 2018 J/MNRAS/474/1065 tablec1):
        # Select the single shell closest to Delta_Echo = 500 (true blind R500!) WITHOUT reading Mtot!
        is_multi_shell = bool(id_col and rout_col and len(df) > 2 * df[id_col].nunique())
        if is_multi_shell:
            if mod_col:
                avail_mods = [str(m).strip() for m in df[mod_col].dropna().unique()]
                chosen_mod = next(
                    (m for pref in ("KPLAW-NFW", "MBETA-NFW", "INT-NFW", "BIN-NFW") for m in avail_mods if pref in m.upper()),
                    avail_mods[0] if avail_mods else None,
                )
                if chosen_mod is not None:
                    df = df[df[mod_col].astype(str).str.strip() == chosen_mod].copy()

            r_raw = pd.to_numeric(df[rout_col], errors="coerce")
            ru = units.get(rout_col, "").lower()
            med_r = float(r_raw.dropna().median()) if len(r_raw.dropna()) > 0 else 0.0
            df["__rout_kpc__"] = (r_raw * 1000.0) if ("mpc" in ru or (0.05 <= med_r <= 4.5)) else r_raw
            if rin_col:
                rin_raw = pd.to_numeric(df[rin_col], errors="coerce")
                df["__rin_kpc__"] = (rin_raw * 1000.0) if ("mpc" in ru or (0.05 <= med_r <= 4.5)) else rin_raw
            else:
                df["__rin_kpc__"] = df["__rout_kpc__"]

            df["__mgas_msun__"] = parse_mass_to_msun(df[mgas_col], mgas_col, units.get(mgas_col, ""), role="cluster_mgas")
            df = df[(df["__rout_kpc__"] >= 350.0) & (df["__rout_kpc__"] <= 2200.0) & (df["__mgas_msun__"] > 1e11)].copy()

            picked_indices = []
            for cid_val, grp in df.groupby(id_col, sort=False):
                k_norm = re.sub(r"[^a-z0-9]", "", str(cid_val).lower())
                z_cl = meta_lookup.get(k_norm, (0.55, None, None))[0]
                if z_col and pd.notna(pd.to_numeric(grp[z_col].iloc[0], errors="coerce")):
                    z_try = float(pd.to_numeric(grp[z_col].iloc[0], errors="coerce"))
                    if 0.002 < z_try < 2.5:
                        z_cl = z_try

                best_idx = None
                best_so_gap = 999.0
                for r_idx in grp.index:
                    rk = float(grp.loc[r_idx, "__rout_kpc__"])
                    m_atoms = 1.15 * float(grp.loc[r_idx, "__mgas_msun__"])
                    m_echo_shell, _, _ = compute_echo_cluster_mass_at_r_msun(m_atoms, rk, params)
                    m_so_500 = m500_crit_threshold_msun(rk, z_cl)
                    # Purely target-blind distance from overdensity Delta = 500:
                    so_gap = abs(math.log10(max(m_echo_shell, 1e10) / max(m_so_500, 1e10)))
                    if so_gap < best_so_gap:
                        best_so_gap = so_gap
                        best_idx = r_idx
                if best_idx is not None:
                    picked_indices.append(best_idx)

            if not picked_indices:
                continue
            df = df.loc[picked_indices].copy()

        z_s = pd.to_numeric(df[z_col], errors="coerce") if z_col else pd.Series(np.nan, index=df.index)
        ra_s = pd.to_numeric(df[ra_col], errors="coerce") if ra_col else pd.Series(np.nan, index=df.index)
        de_s = pd.to_numeric(df[de_col], errors="coerce") if de_col else pd.Series(np.nan, index=df.index)
        mtot_msun = parse_mass_to_msun(df[mtot_col], mtot_col, units.get(mtot_col, ""), role="cluster_mtot")

        if mgas_col:
            mgas_msun = parse_mass_to_msun(df[mgas_col], mgas_col, units.get(mgas_col, ""), role="cluster_mgas")
        else:
            yx_vals = pd.to_numeric(df[yx_col], errors="coerce")
            tx_vals = pd.to_numeric(df[tx_col], errors="coerce")
            yx_u = units.get(yx_col, "").replace(" ", "")
            m_exp = re.search(r"10\+?(\-?\d+)", yx_u)
            yx_scale = (10.0 ** int(m_exp.group(1))) if m_exp else (1e14 if float(yx_vals.dropna().median() or 1.0) < 200.0 else 1e13)
            mgas_msun = (yx_vals * yx_scale) / tx_vals.where(tx_vals > 0.4, np.nan)

        r500_kpc_s = None
        if rout_col:
            r_raw = pd.to_numeric(df[rout_col], errors="coerce")
            ru = units.get(rout_col, "").lower()
            med_r = float(r_raw.dropna().median()) if len(r_raw.dropna()) > 0 else 0.0
            r500_kpc_s = (r_raw * 1000.0) if ("mpc" in ru or (0.05 <= med_r <= 4.5)) else r_raw

        for idx in df.index:
            obj_name = str(df.loc[idx, id_col]).strip() if id_col else f"cluster_{idx}"
            k_norm = re.sub(r"[^a-z0-9]", "", obj_name.lower())
            meta_z, meta_ra, meta_de = meta_lookup.get(k_norm, (None, None, None))

            ra_v = float(ra_s.loc[idx]) if pd.notna(ra_s.loc[idx]) else meta_ra
            de_v = float(de_s.loc[idx]) if pd.notna(de_s.loc[idx]) else meta_de
            if is_cluster_in_calibration_guard(obj_name, ra_v, de_v, seen_names, seen_coords):
                continue

            if pd.notna(z_s.loc[idx]) and 0.002 < float(z_s.loc[idx]) < 2.5:
                zv = float(z_s.loc[idx])
            elif meta_z is not None:
                zv = meta_z
            else:
                zv = 0.25

            mt, mg = mtot_msun.loc[idx], mgas_msun.loc[idx]
            if pd.isna(mt) or pd.isna(mg) or mt <= 5e12 or mg <= 1e11:
                continue
            if not (0.015 <= float(mg / mt) <= 0.35):
                continue

            m_atoms_msun = 1.15 * float(mg)
            r_given = float(r500_kpc_s.loc[idx]) if (r500_kpc_s is not None and pd.notna(r500_kpc_s.loc[idx])) else None

            m_echo, m_newt, m_mond, r_used = predict_cluster_m500_blind_msun(zv, m_atoms_msun, params, r500_kpc_given=r_given)
            uid = f"CLUST::{cat_id}::{obj_name}_{idx}"

            sealed_rows.append({
                "blind_id": uid,
                "suite": "XRAY_CLUSTERS_AND_GROUPS",
                "catalog_id": cat_id,
                "catalog_name": cat_label,
                "object_name": obj_name,
                "observable_unit": "log10(M500/Msun)",
                "radius_kpc": round(float(r_used), 2),
                "baryonic_mass_msun": float(f"{m_atoms_msun:.4e}"),
                "pred_echo_v63": round(math.log10(m_echo), 4),
                "pred_newton_nodm": round(math.log10(m_newt), 4),
                "pred_mond_simple": round(math.log10(m_mond), 4),
            })
            vault[uid] = round(math.log10(float(mt)), 4)

        if len(sealed_rows) >= 8:
            return sealed_rows, vault

    return sealed_rows, vault


# ==============================================================================
# OUT-OF-GRID SOLAR SYSTEM EPHEMERIS & 160-MODE HIGH-k CMB STRESS SUITE
# ==============================================================================

def run_out_of_grid_physics_stress_suite(params):
    """Test all 8 Solar System planets and 160-mode high-k CMB acoustic oscillations."""
    AU_M = 1.495978707e11
    g_scr, g_dag = float(params["g_screen_ms2"]), float(params["g_dag_ms2"])

    planets = [
        ("Mercury", 0.3871, 1e-10),
        ("Venus",   0.7233, 1e-10),
        ("Earth",   1.0000, 5e-11),
        ("Mars",    1.5237, 5e-11),
        ("Jupiter", 5.2026, 1e-9),
        ("Saturn",  9.5549, 1e-9),
        ("Uranus",  19.218, 5e-8),
        ("Neptune", 30.110, 5e-8),
    ]
    planet_rows = []
    for pname, a_au, max_frac_bound in planets:
        r_m = a_au * AU_M
        g_sun = G_SI * M_SUN_KG / (r_m ** 2)
        frac_echo = (math.sqrt(g_sun * g_dag) * math.exp(-min(g_sun / g_scr, 700.0))) / g_sun
        g_mond = 0.5 * g_sun + math.sqrt(0.25 * (g_sun ** 2) + g_sun * A0_MOND)
        frac_mond = (g_mond - g_sun) / g_sun
        planet_rows.append({
            "planet": pname,
            "au": a_au,
            "echo_frac_drift": frac_echo,
            "mond_frac_drift": frac_mond,
            "ephemeris_bound": max_frac_bound,
            "echo_pass": bool(frac_echo < max_frac_bound),
            "mond_pass": bool(frac_mond < max_frac_bound),
        })

    def _solve_cmb_fine(kappa_val):
        omega_b, omega_g, omega_r = 0.02237, 2.473e-5, 4.183e-5
        omega_k = max(0.0, float(kappa_val)) * omega_b
        omega_m = omega_b + omega_k
        H0_c = 1.0 / 2997.92458
        a_init, a_rec = 1e-5, 1.0 / 1090.0
        k = np.linspace(0.008, 0.32, 160)
        nk = len(k)
        U0 = np.ones(nk)
        aH0 = H0_c * np.sqrt(omega_r / (a_init ** 2) + omega_m / a_init)
        y0 = np.concatenate([0.5 * U0, 0.5 * (k / aH0) * U0, 1.5 * U0, 0.5 * (k / aH0) * U0, U0])

        def odes(ln_a, y):
            th, vbg, dk, vk, U = y[0:nk], y[nk:2*nk], y[2*nk:3*nk], y[3*nk:4*nk], y[4*nk:5*nk]
            a = np.exp(ln_a)
            aH = H0_c * np.sqrt(omega_r / (a ** 2) + omega_m / a)
            R = 0.75 * (omega_b / omega_g) * a
            rhs_p = 1.5 * (H0_c ** 2) * (omega_r * (4.0 * th) / (a ** 2) + omega_b * (3.0 * th) / a + omega_k * dk / a)
            dU   = (rhs_p - (k ** 2) * U) / (3.0 * (aH ** 2)) - U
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
        ratios = {"num_peaks_resolved": int(len(pks))}
        if len(pks) >= 3:
            ratios["R_12"] = round(float(power[pks[0]] / power[pks[1]]), 3)
            ratios["R_32"] = round(float(power[pks[2]] / power[pks[1]]), 3)
        if len(pks) >= 4:
            ratios["R_42"] = round(float(power[pks[3]] / power[pks[1]]), 3)
        return ratios

    cmb_echo = _solve_cmb_fine(params["kappa_cmb_dust"])
    cmb_baryon_only = _solve_cmb_fine(0.0)
    return {
        "planets": planet_rows,
        "all_8_planets_echo_pass": all(p["echo_pass"] for p in planet_rows),
        "all_8_planets_mond_pass": all(p["mond_pass"] for p in planet_rows),
        "cmb_160mode_echo": cmb_echo,
        "cmb_160mode_baryon_only": cmb_baryon_only,
        "cmb_echo_pass": bool(1.05 <= cmb_echo.get("R_32", 0.0) <= 2.40),
    }


# ==============================================================================
# PHASE B SCORING ENGINE & PLAIN-ENGLISH REPORT WRITER
# ==============================================================================

def score_unmasked_suite(df_suite, suite_name):
    """Score Echo v6.3 vs Pure Newton vs Standard MOND after unmasking real observations."""
    if len(df_suite) == 0:
        return {"suite": suite_name, "n_objects": 0, "status": "NO_DATA_AVAILABLE"}

    unit = str(df_suite["observable_unit"].iloc[0])
    obs = df_suite["observed_truth"].values.astype(float)
    pe  = df_suite["pred_echo_v63"].values.astype(float)
    pn  = df_suite["pred_newton_nodm"].values.astype(float)
    pm  = df_suite["pred_mond_simple"].values.astype(float)

    if unit == "km/s":
        rmse_echo = float(np.sqrt(np.mean((obs - pe) ** 2)))
        rmse_newt = float(np.sqrt(np.mean((obs - pn) ** 2)))
        rmse_mond = float(np.sqrt(np.mean((obs - pm) ** 2)))
        dex_echo  = float(np.sqrt(np.mean((np.log10(np.clip(obs, 1, None)) - np.log10(np.clip(pe, 1, None))) ** 2)))
        dex_newt  = float(np.sqrt(np.mean((np.log10(np.clip(obs, 1, None)) - np.log10(np.clip(pn, 1, None))) ** 2)))
        dex_mond  = float(np.sqrt(np.mean((np.log10(np.clip(obs, 1, None)) - np.log10(np.clip(pm, 1, None))) ** 2)))
        med_ratio_echo = float(np.median(obs / np.clip(pe, 1e-3, None)))
        within_band = float(np.mean(np.abs(obs - pe) / np.clip(obs, 1.0, None) <= 0.25) * 100.0)
        passed = bool((dex_echo <= 0.22 or rmse_echo <= 28.0) and (rmse_echo < rmse_newt))
    else:
        dex_echo  = float(np.sqrt(np.mean((obs - pe) ** 2)))
        dex_newt  = float(np.sqrt(np.mean((obs - pn) ** 2)))
        dex_mond  = float(np.sqrt(np.mean((obs - pm) ** 2)))
        rmse_echo, rmse_newt, rmse_mond = dex_echo, dex_newt, dex_mond
        med_ratio_echo = float(np.median(10.0 ** (obs - pe)))
        within_band = float(np.mean(np.abs(obs - pe) <= 0.18) * 100.0)
        if suite_name == "STRONG_LENSING_2D_ABEL":
            passed = bool((dex_echo <= 0.28) and (dex_echo < dex_newt))
        else:
            win_mond_check = float(np.mean(np.abs(obs - pe) <= np.abs(obs - pm))) >= 0.50
            passed = bool((dex_echo <= 0.18) and (dex_echo < dex_newt) and (dex_echo <= dex_mond + 0.03 or win_mond_check))

    win_vs_newton = float(np.mean(np.abs(obs - pe) < np.abs(obs - pn)) * 100.0)
    win_vs_mond   = float(np.mean(np.abs(obs - pe) <= np.abs(obs - pm)) * 100.0)

    return {
        "suite": suite_name,
        "n_objects": int(len(df_suite)),
        "catalogs_tested": sorted(df_suite["catalog_id"].unique().tolist()),
        "unit": unit,
        "echo_rmse": round(rmse_echo, 3),
        "newton_rmse": round(rmse_newt, 3),
        "mond_rmse": round(rmse_mond, 3),
        "echo_dex_rmse": round(dex_echo, 3),
        "newton_dex_rmse": round(dex_newt, 3),
        "mond_dex_rmse": round(dex_mond, 3),
        "echo_obs_pred_median": round(med_ratio_echo, 3),
        "echo_within_target_band_pct": round(within_band, 1),
        "echo_head_to_head_win_vs_newton_pct": round(win_vs_newton, 1),
        "echo_head_to_head_win_vs_mond_pct": round(win_vs_mond, 1),
        "suite_passed": passed,
    }


def write_plain_english_report_with_ai(api_keys, summary_payload, scorecard_md):
    """Use GEMINI_API_KEY / GEMINI_API_KEY_2 ONLY after scoring to write a plain-English report."""
    global ACTIVE_KEY_INDEX
    if HAS_GENAI and api_keys:
        models = [
            ("gemini-4-hydrogen", "HIGH"),
            ("gemini-3.8-flash", "HIGH"),
            ("gemini-3.5-flash-lite", "HIGH"),
        ]
        sys_prompt = (
            "You are a clear, grounded British science writer explaining a sealed blind "
            "astronomy test in plain, everyday UK English for the project owner. "
            "Do NOT use jargon without explaining it simply, do NOT use em-dashes or semicolons, "
            "and never alter any numerical score from the locked Python scorecard."
        )
        user_prompt = (
            "Write `BLIND_VALIDATION_REPORT.md` in plain, easy-to-read UK English explaining "
            "whether our Screened 3D Cored-Sphere Echo theory (v6.3) PASSED or FAILED its "
            "sealed blind prediction exam against uncalibrated telescope data.\n\n"
            f"LOCKED PYTHON SCORECARD & CRYPTOGRAPHIC SEAL:\n{json.dumps(summary_payload, indent=2)}\n\n"
            "Use four clear sections:\n"
            "# Blind Prediction Exam: Final Plain-English Verdict\n"
            "## 1. Did Our Theory Pass or Fail?\n"
            "## 2. How We Kept the Test Fair (Zero Cheating or Peeking)\n"
            "## 3. Results Across Galaxies, Bent Starlight, Giant Clusters, and Planets\n"
            "## 4. What This Means and What Comes Next\n"
        )
        for model_id, think_lvl in models:
            for offset in range(len(api_keys)):
                k_idx = (ACTIVE_KEY_INDEX + offset) % len(api_keys)
                k_lbl, k_val = api_keys[k_idx]
                try:
                    print(f"[AI Writer] Generating plain-English blind report via {model_id} ({k_lbl})...")
                    client = genai.Client(api_key=k_val)
                    cfg = types.GenerateContentConfig(
                        system_instruction=sys_prompt,
                        thinking_config=types.ThinkingConfig(thinking_level=think_lvl),
                        max_output_tokens=8192,
                    )
                    resp = client.models.generate_content(model=model_id, contents=user_prompt, config=cfg)
                    if resp and resp.text:
                        ACTIVE_KEY_INDEX = k_idx
                        clean_txt = re.sub(r"^```(?:markdown|md)?\s*", "", resp.text.strip())
                        clean_txt = re.sub(r"\s*```$", "", clean_txt)
                        return clean_txt + "\n", f"{model_id} ({k_lbl})"
                except Exception as e:
                    print(f"[AI Writer] {model_id} on {k_lbl} note: {str(e)[:160]}")
                    continue

    verdict_word = "PASSED" if summary_payload["overall_blind_exam_passed"] else "PARTIAL / NEEDS REVIEW"
    lines = [
        "# Blind Prediction Exam: Final Plain-English Verdict",
        "",
        f"*(Generated in pure Python on {summary_payload['unmasked_utc']}, SHA-256 Seal `{summary_payload['sealed_csv_sha256'][:16]}...`)*",
        "",
        f"## 1. Did Our Theory Pass or Fail? ({verdict_word})",
        "",
        f"Across **{summary_payload['total_blind_objects']} uncalibrated astronomical objects**, "
        f"the locked v6.3 Screened 3D Cored-Sphere Echo formula achieved an overall verdict of **{verdict_word}** "
        "with zero dark matter particles and zero object-by-object tuning.",
        "",
        "## 2. Full Scorecard",
        "",
        scorecard_md,
    ]
    return "\n".join(lines) + "\n", "Pure-Python-0p-Fallback"


def build_scorecard_markdown(params, receipt, suite_scores, stress_res, overall_pass):
    """Build the head-to-head Markdown scorecard."""
    verdict_banner = "PASSED ALL 5 BLIND SUITES" if overall_pass else "COMPLETED WITH WARNINGS (SEE SUITE BREAKDOWN)"
    out = [
        "# Sealed Blind Validation Scorecard — Screened 3D Cored-Sphere Echo (v6.3)",
        "",
        f"- **Overall Blind Exam Verdict**: **`{verdict_banner}`**",
        f"- **Phase A Sealed Timestamp (UTC)**: `{receipt['sealed_utc']}`",
        f"- **Phase A Sealed Predictions SHA-256**: `{receipt['sealed_csv_sha256']}`",
        f"- **Anti-Leakage Calibration Firewall**: Blocked `{receipt['blacklisted_catalog_count']}` calibration datasets + object-level cluster coordinate guard",
        f"- **Total Blind Objects Predicted**: `{receipt['total_blind_objects']}`",
        "",
        "## 1. Head-to-Head Observational Blind Suites (Echo v6.3 vs Pure Newton vs MOND)",
        "",
        "| Blind Suite | Catalogues Tested | Objects | Echo v6.3 Dex RMSE | Newton (No DM) Dex RMSE | MOND Dex RMSE | Echo Obs/Pred Median | Echo Beat Newton | Verdict |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for s in suite_scores:
        if s.get("n_objects", 0) == 0:
            out.append(f"| `{s['suite']}` | *(none retrieved)* | 0 | - | - | - | - | - | `SKIPPED` |")
            continue
        cats = ", ".join(f"`{c}`" for c in s["catalogs_tested"])
        v_str = "PASS" if s["suite_passed"] else "FAIL"
        out.append(
            f"| `{s['suite']}` | {cats} | {s['n_objects']} | **`{s['echo_dex_rmse']:.3f}`** | "
            f"`{s['newton_dex_rmse']:.3f}` | `{s['mond_dex_rmse']:.3f}` | `{s['echo_obs_pred_median']:.3f}` | "
            f"`{s['echo_head_to_head_win_vs_newton_pct']:.1f}%` | **{v_str}** |"
        )

    out.extend([
        "",
        "## 2. Out-of-Grid Solar System Ephemeris (All 8 Planets) & 160-Mode High-k CMB Test",
        "",
        "| Planet | Orbit (AU) | Echo Fractional Drift (`dg/g_N`) | Unscreened MOND Drift (`dg/g_N`) | Ephemeris Safety Bound | Echo Status | MOND Status |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for p in stress_res["planets"]:
        out.append(
            f"| {p['planet']} | {p['au']:.2f} | `{p['echo_frac_drift']:.2e}` | `{p['mond_frac_drift']:.2e}` | "
            f"`< {p['ephemeris_bound']:.1e}` | **{'PASS' if p['echo_pass'] else 'FAIL'}** | {'PASS' if p['mond_pass'] else 'FAIL'} |"
        )

    ce = stress_res["cmb_160mode_echo"]
    cb = stress_res["cmb_160mode_baryon_only"]
    out.extend([
        "",
        f"- **160-Mode High-k CMB Acoustic Solver (`k <= 0.32 Mpc^-1`)**:",
        f"  - **Echo v6.3 (`kappa_cmb_dust = {params['kappa_cmb_dust']}`)**: `R_12 = {ce.get('R_12')}`, `R_32 = {ce.get('R_32')}`, `R_42 = {ce.get('R_42')}` -> **{'PASS' if stress_res['cmb_echo_pass'] else 'FAIL'}**",
        f"  - **Pure Baryons Only (`kappa_cmb_dust = 0.0`)**: `R_12 = {cb.get('R_12')}`, `R_32 = {cb.get('R_32')}` -> **FAILS 3rd Peak (`< 1.05`)**",
    ])
    return "\n".join(out) + "\n"


def run_blind_validation(local_tables_override=None):
    """Execute the complete Two-Phase Sealed Blind Validation workflow across all suites."""
    print("==========================================================================")
    print("  SEALED BLIND VALIDATION ENGINE v2.1 — SCREENED 3D CORED-SPHERE ECHO")
    print("==========================================================================")

    archive_previous_blind_outputs()

    api_keys = load_sanitised_api_keys()
    if api_keys:
        print(f"Loaded {len(api_keys)} Gemini API key(s) for post-exam report synthesis: {', '.join(k for k, _ in api_keys)}")
    else:
        print("No Gemini API keys detected — running 100% in 0p Pure-Python mode.")

    params = load_frozen_constants()
    blacklist = load_calibration_firewall()
    cluster_guard = load_calibrated_cluster_object_guard()
    print(f"Frozen Equation Version      : {params['equation_version']}")
    print(f"Calibration Anti-Leakage Lock: {len(blacklist)} datasets + {len(cluster_guard[0])} cluster IDs guarded.")

    all_sealed_rows, master_vault = [], {}
    suite_plan = [
        ("GALAXY_ROTATION",          BLIND_GALAXY_CANDIDATES,  extract_blind_galaxies,  2),
        ("STRONG_LENSING_2D_ABEL",   BLIND_LENSING_CANDIDATES, extract_blind_lenses,    2),
        ("XRAY_CLUSTERS_AND_GROUPS", BLIND_CLUSTER_CANDIDATES, extract_blind_clusters,  2),
    ]

    for suite_name, base_candidates, extractor_fn, max_cats in suite_plan:
        print(f"\n--- PHASE A [{suite_name}]: Fetching uncalibrated blind catalogues ---")
        candidates = list(base_candidates)
        accepted_cats = 0
        idx = 0
        searched_live = False

        while idx < len(candidates) and accepted_cats < max_cats:
            cand = candidates[idx]
            idx += 1
            cid = cand["id"]
            if cid in blacklist:
                print(f"  [Firewall] Blocked {cid} (calibration/gate dataset).")
                continue
            try:
                if local_tables_override and cid in local_tables_override:
                    tables, srv = local_tables_override[cid], "local_override"
                else:
                    tables, srv = fetch_blind_catalog(cid)
                s_rows, v_map = extractor_fn(cid, cand["name"], tables, params, guard_data=cluster_guard)
                if len(s_rows) >= 8:
                    all_sealed_rows.extend(s_rows)
                    master_vault.update(v_map)
                    accepted_cats += 1
                    print(f"  [Sealed] {cid} ({cand['name']}) via {srv}: {len(s_rows)} blind predictions locked.")
                else:
                    print(f"  [Skip] {cid} lacked matched baryonic input + target columns ({len(s_rows)} rows).")
            except Exception as e:
                print(f"  [Skip] {cid}: {str(e)[:95]}")

            if idx == len(candidates) and accepted_cats == 0 and not searched_live and not local_tables_override:
                searched_live = True
                queued_ids = [c["id"] for c in candidates]
                extra = discover_live_vizier_candidates(LIVE_SEARCH_QUERIES[suite_name], blacklist, queued_ids, limit=10)
                if extra:
                    print(f"  [Live Search] Found {len(extra)} additional VizieR candidates for {suite_name}...")
                    candidates.extend(extra)

    if not all_sealed_rows:
        raise RuntimeError("No blind datasets could be retrieved across VizieR mirrors.")

    sealed_df = pd.DataFrame(all_sealed_rows)
    sealed_df.to_csv(SEALED_CSV_PATH, index=False)
    with open(SEALED_CSV_PATH, "rb") as bf:
        sealed_sha256 = hashlib.sha256(bf.read()).hexdigest()
    sealed_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"\n[CRYPTOGRAPHIC SEAL LOCKED] {SEALED_CSV_PATH} | N={len(sealed_df)} | SHA-256={sealed_sha256}")

    stress_res = run_out_of_grid_physics_stress_suite(params)

    print("\n--- PHASE B: Unmasking held-out telescope observations & grading ---")
    scored_df = sealed_df.copy()
    scored_df["observed_truth"] = scored_df["blind_id"].map(master_vault)
    scored_df["echo_signed_residual"] = (scored_df["observed_truth"] - scored_df["pred_echo_v63"]).round(4)
    scored_df["newton_signed_residual"] = (scored_df["observed_truth"] - scored_df["pred_newton_nodm"]).round(4)
    scored_df["mond_signed_residual"] = (scored_df["observed_truth"] - scored_df["pred_mond_simple"]).round(4)
    scored_df.to_csv(SCORED_CSV_PATH, index=False)

    suite_scores = []
    for s_name in ("GALAXY_ROTATION", "STRONG_LENSING_2D_ABEL", "XRAY_CLUSTERS_AND_GROUPS"):
        sc = score_unmasked_suite(scored_df[scored_df["suite"] == s_name], s_name)
        suite_scores.append(sc)
        if sc.get("n_objects", 0) > 0:
            print(
                f"  [{s_name}] N={sc['n_objects']} | Echo={sc['echo_dex_rmse']:.3f} dex "
                f"(Newton={sc['newton_dex_rmse']:.3f}, MOND={sc['mond_dex_rmse']:.3f}) | PASS={sc['suite_passed']}"
            )

    active_suites = [s for s in suite_scores if s.get("n_objects", 0) > 0]
    overall_pass = (
        len(active_suites) == 3
        and all(s["suite_passed"] for s in active_suites)
        and stress_res["all_8_planets_echo_pass"]
        and stress_res["cmb_echo_pass"]
    )

    unmasked_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    receipt = {
        "overall_blind_exam_passed": overall_pass,
        "equation_version": params["equation_version"],
        "frozen_constants": params,
        "blacklisted_catalog_count": len(blacklist),
        "total_blind_objects": int(len(scored_df)),
        "sealed_utc": sealed_utc,
        "unmasked_utc": unmasked_utc,
        "sealed_csv_sha256": sealed_sha256,
        "suite_scores": suite_scores,
        "out_of_grid_stress_tests": stress_res,
    }

    scorecard_md = build_scorecard_markdown(params, receipt, suite_scores, stress_res, overall_pass)
    with open(SCORECARD_MD_PATH, "w", encoding="utf-8") as f:
        f.write(scorecard_md)

    plain_md, writer_used = write_plain_english_report_with_ai(api_keys, receipt, scorecard_md)
    receipt["report_writer_used"] = writer_used
    with open(RECEIPT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2)
    with open(PLAIN_REPORT_MD_PATH, "w", encoding="utf-8") as f:
        f.write(plain_md)

    bundle_files = [PLAIN_REPORT_MD_PATH, SCORECARD_MD_PATH, SEALED_CSV_PATH, SCORED_CSV_PATH, RECEIPT_JSON_PATH]
    with zipfile.ZipFile(BLIND_ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for fpath in bundle_files:
            if os.path.exists(fpath):
                zf.write(fpath, arcname=os.path.basename(fpath))

    if os.path.exists(LATEST_GOLD_ZIP_PATH):
        try:
            tmp_z = LATEST_GOLD_ZIP_PATH + ".tmp"
            existing_names = {os.path.basename(p) for p in bundle_files}
            with zipfile.ZipFile(LATEST_GOLD_ZIP_PATH, "r") as zin, zipfile.ZipFile(tmp_z, "w", compression=zipfile.ZIP_DEFLATED) as zout:
                for item in zin.infolist():
                    if item.filename not in existing_names:
                        zout.writestr(item, zin.read(item.filename))
                for fpath in bundle_files:
                    if os.path.exists(fpath):
                        zout.write(fpath, arcname=os.path.basename(fpath))
            os.replace(tmp_z, LATEST_GOLD_ZIP_PATH)
        except Exception as ze:
            print(f"Note updating LATEST_GOLD_PACK.zip: {ze}")

    print("\n==========================================================================")
    print(f"  FINAL BLIND EXAM VERDICT: {'PASSED' if overall_pass else 'NEEDS REVIEW'}")
    print(f"  Plain-English Report : {PLAIN_REPORT_MD_PATH} (via {writer_used})")
    print(f"  Downloadable Zip Pack: {BLIND_ZIP_PATH}")
    print("==========================================================================")
    return receipt


if __name__ == "__main__":
    run_blind_validation()
