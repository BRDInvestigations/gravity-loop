import os, sys, json, time
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from astroquery.vizier import Vizier
from google import genai
from google.genai import types

os.makedirs("data", exist_ok=True)
os.makedirs("history", exist_ok=True)

HISTORY_PATH = "history/loop_history.jsonl"
STATE_PATH   = "history/model_state.json"
SUMMARY_PATH = "history/SUMMARY.md"

# High-throughput business quota: 6 full discovery loops per workflow trigger!
CYCLES_PER_RUN = int(os.environ.get("CYCLES_PER_RUN", "6"))

SEED_CATALOGS = [
    {"id": "J/AJ/149/180",    "name": "LITTLE_THINGS_Dwarfs_Oh2015"},
    {"id": "J/A+A/370/765",   "name": "Ursa_Major_Spirals_Verheijen2001"},
    {"id": "J/A+A/490/555",   "name": "GHASP_Spirals_Epinat2008"},
    {"id": "J/MNRAS/385/553", "name": "GHASP_Kinematics_Dicaire2008"},
    {"id": "J/A+A/565/A31",   "name": "DiskMass_Survey_Martinsson2013"},
    {"id": "J/AJ/136/2563",   "name": "THINGS_Sample_Walter2008"},
    {"id": "J/A+A/678/A208",  "name": "Gaia_DR3_MilkyWay_Jiao2023"},
    {"id": "J/MNRAS/466/392", "name": "SUPERTHINGS_Dwarfs_Iorio2017"},
]

VIZIER_SERVERS = [
    "vizier.cfa.harvard.edu",
    "vizier.cds.unistra.fr",
    "vizier.nao.ac.jp",
    "vizier.idia.ac.za",
]

# Verified Gemini 4 Frontier Cascade (exact valid thinking_level per model!)
MODEL_CASCADE = [
    ("gemini-4-carbon",   "HIGH",  65536),
    ("gemini-4-neon",     "XHIGH", 65536),
    ("gemini-4-argon",    "HIGH",  65536),
    ("gemini-4-hydrogen", "XHIGH", 32768),
    ("gemini-3.8-flash",  "HIGH",  32768),
]

# Static system instruction enables Gemini 4 automatic implicit caching across cycles
SYSTEM_PHYSICS_PROMPT = """
You are our Lead Theoretical Astrophysicist and Strict Anti-Overfitting Critic developing our dark-matter-free gravity framework:
Screened 3D Cored-Sphere Echo Equation:
V_tot^2(R) = V_bar^2(R) + sqrt(G * M_atoms * g_dag) * [1 - (Rc/R)*arctan(R/Rc)] * exp(-g_bar / g_screen)

Core Physical Principles & Non-Negotiable Anti-Overfitting Rules:
1. ZERO dark matter halos and ZERO per-galaxy free tuning parameters. Every constant must derive from observable atomic mass (stars + 1.33 * HI gas), disk geometry (R_disk, surface brightness), or universal acceleration scales (g_dag, g_screen).
2. Solar System Cassini Safety Lock: At Saturn's orbit (R = 9.58 AU, g_Sun = 6.462e-5 m/s^2), g_Sun / g_screen_ms2 MUST remain > 100 so exp(-g_bar / g_screen) < 3.7e-44 << Cassini bound (1e-13 m/s^2).
3. Propose AT MOST ONE physically motivated hypothesis or universal parameter refinement per cycle.
4. Only output verdict = "ACCEPT_CANDIDATE" when the crawled dataset contains genuine radial kinematic velocity measurements (R and V_obs) that quantitatively support the refinement without breaking prior spiral/dwarf/ETG benchmarks; otherwise output "HOLD_BASELINE" or "CATALOG_METADATA_ONLY".
5. Always write your quantitative assessment in rigorous UK English and output strictly valid JSON matching the requested schema.
""".strip()

DEFAULT_STATE = {
    "equation_version": "v1.0_Screened_3D_Cored_Sphere_Echo",
    "g_dag_ms2": 1.28825e-10,
    "g_screen_ms2": 9.625e-10,
    "kappa": 0.5492,
    "beta": -0.0366,
    "y_disk_spiral": 0.435,
    "y_etg_spheroid": 0.854,
    "accepted_upgrades": [
        "Baseline SPARC 175 LTG 5-fold CV (22.29 km/s RMSE)",
        "ETG old-stellar M/L = 0.854 via LOOCV (50.48 km/s RMSE)"
    ],
    "rejected_hypotheses": [
        "Linear gas-metallicity M/L boost on THINGS (+4.96 km/s worse OOS)"
    ],
    "search_keywords_queue": [
        "galaxy rotation curve HI",
        "dwarf galaxy kinematics rotation",
        "low surface brightness galaxy rotation",
        "Halpha Fabry-Perot rotation curves",
        "spiral galaxy mass models HI",
        "early-type galaxy planetary nebulae kinematics",
    ],
}

def load_or_init_state():
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_STATE, f, indent=2)
    return dict(DEFAULT_STATE)

def save_state(state):
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

def load_tested_ids():
    tested = {"J/AJ/152/157"}
    if os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s.startswith("{"):
                    tested.add(json.loads(s).get("vizier_id", ""))
    else:
        with open(HISTORY_PATH, "w", encoding="utf-8") as f:
            f.write(json.dumps({
                "cycle": 0, "dataset": "SPARC_LTG_175",
                "vizier_id": "J/AJ/152/157", "status": "BASELINE_FROZEN"
            }) + "\n")
    return tested

def check_saturn_safety(g_screen_ms2):
    g_saturn = 6.462e-5
    return (g_screen_ms2 > 0) and ((g_saturn / g_screen_ms2) > 100.0)

def discover_next_catalog(tested_ids, state):
    for item in SEED_CATALOGS:
        if item["id"] not in tested_ids:
            return item

    kw_queue = state.get("search_keywords_queue", ["galaxy rotation curve"])
    for kw in list(kw_queue):
        for srv in VIZIER_SERVERS[:2]:
            try:
                v = Vizier(vizier_server=srv, timeout=45)
                found = v.find_catalogs(kw, max_catalogs=30)
                for cat_id, cat_info in found.items():
                    if cat_id not in tested_ids and cat_id.startswith(("J/", "VII/")):
                        desc = str(getattr(cat_info, "description", kw))[:48].replace(" ", "_")
                        return {"id": cat_id, "name": f"Auto_{desc}"}
            except Exception as e:
                print(f"VizieR search warning on {srv} for '{kw}': {e}")
    return None

def fetch_catalog_tables(cat_id):
    last_err = None
    for srv in VIZIER_SERVERS:
        try:
            print(f"Fetching {cat_id} via mirror [{srv}]...")
            v = Vizier(columns=["*"], row_limit=3000, vizier_server=srv, timeout=60)
            cats = v.get_catalogs(cat_id)
            if len(cats) > 0:
                out = [(tname, cats[tname].to_pandas()) for tname in cats.keys()]
                return out, srv
        except Exception as e:
            print(f"Mirror {srv} failed for {cat_id}: {e}")
            last_err = e
    raise RuntimeError(f"All VizieR mirrors failed for {cat_id}: {last_err}")

def build_python_digest(dfs):
    digest = []
    total_rows = 0
    for tname, df in dfs:
        total_rows += len(df)
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        stats_block = ""
        if num_cols:
            stats_block = "\nNumeric Summary (count/mean/std/min/50%/max):\n" + df[num_cols[:12]].describe().round(4).to_string() + "\n"
        sample_rows = df.head(25).to_csv(index=False)
        digest.append(
            f"### Table `{tname}` (rows={len(df)}, columns={list(df.columns)}){stats_block}\nSample CSV Rows:\n{sample_rows}"
        )
    return "\n\n".join(digest), total_rows

def call_carbon_cascade(api_key, user_prompt):
    # Ensure GOOGLE_API_KEY doesn't accidentally shadow GEMINI_API_KEY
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
                    return json.loads(resp.text), f"{model_id} ({think_lvl})"
            except Exception as e:
                err_s = str(e)
                print(f"{model_id} returned: {err_s[:260]}")
                last_err = e
                if any(k in err_s for k in ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED")):
                    time.sleep(6 * (attempt + 1))
                    continue
                break
    raise RuntimeError(f"All Gemini 4 models failed. Check key binding/billing: {last_err}")

def append_master_summary(cycle_num, cat_id, cat_name, model_used, rows, res_json):
    if not os.path.exists(SUMMARY_PATH):
        with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
            f.write("# Screened 3D Cored-Sphere Echo — Carbon Discovery Leaderboard\n\n")
            f.write("| Cycle | VizieR ID | Dataset | Rows | Model | Verdict | Key Takeaway |\n")
            f.write("| :---: | :--- | :--- | :---: | :--- | :---: | :--- |\n")
    verdict = res_json.get("verdict", "INSPECTED")
    takeaway = str(res_json.get("one_line_takeaway", "")).replace("|", "/").replace("\n", " ")
    with open(SUMMARY_PATH, "a", encoding="utf-8") as f:
        f.write(f"| #{cycle_num} | `{cat_id}` | {cat_name} | {rows} | `{model_used}` | **{verdict}** | {takeaway} |\n")

def run_single_cycle(api_key):
    state = load_or_init_state()
    tested = load_tested_ids()
    target = discover_next_catalog(tested, state)
    if not target:
        print("No untested catalogues available.")
        return False

    try:
        dfs, used_mirror = fetch_catalog_tables(target["id"])
    except Exception as fetch_err:
        # Log unreachable/empty catalogue so the crawler never gets stuck on a dead ID
        cycle_num = len(tested)
        with open(HISTORY_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "cycle": cycle_num,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "vizier_id": target["id"],
                "dataset": target["name"],
                "status": "SKIPPED_FETCH_ERROR",
                "error": str(fetch_err)[:200],
            }) + "\n")
        print(f"Skipped {target['id']} due to VizieR fetch error; moving to next!")
        return True

    safe_id = target["id"].replace("/", "_").replace("+", "p")
    for tname, df in dfs:
        t_clean = tname.replace("/", "_").replace("+", "p")
        df.to_csv(f"data/{t_clean}.csv", index=False)

    digest_text, total_rows = build_python_digest(dfs)
    cycle_num = len(tested)

    user_prompt = f"""
CURRENT EVOLVING EQUATION STATE (fed forward from Cycles 0..{cycle_num - 1}):
{json.dumps(state, indent=2)}

NEWLY CRAWLED VIZIER CATALOGUE: {target['id']} ({target['name']}) via mirror {used_mirror}
(Unit Scaling Alert: in J/AJ/149/180 rotdmbar, R and V are scaled by R0.3 and V0.3!)

PYTHON NUMERICAL DIGEST & SAMPLE DATA:
{digest_text[:35000]}

Return ONLY valid JSON with these exact keys:
{{
  "columns_identified": "exact radius, velocity, error, and baryonic mass/luminosity columns + units",
  "quantitative_assessment": "thorough multi-paragraph UK English physics critique calculating/estimating residuals against our frozen Screened 3D Cored-Sphere Echo state",
  "proposed_single_refinement": "exact mathematical/physical statement of the single candidate refinement (or why baseline holds)",
  "proposed_g_screen_ms2": {state['g_screen_ms2']},
  "verdict": "HOLD_BASELINE or ACCEPT_CANDIDATE or CATALOG_METADATA_ONLY",
  "one_line_takeaway": "concise 15-word summary for SUMMARY.md leaderboard",
  "next_vizier_search_keyword": "fresh VizieR search query to find high-resolution rotation curves"
}}
"""
    res_json, model_used = call_carbon_cascade(api_key, user_prompt)

    cand_g_scr = float(res_json.get("proposed_g_screen_ms2", state["g_screen_ms2"]))
    saturn_ok = check_saturn_safety(cand_g_scr)
    if not saturn_ok:
        res_json["verdict"] = "REJECTED_SATURN_VIOLATION"

    new_kw = res_json.get("next_vizier_search_keyword", "").strip()
    if new_kw and new_kw not in state["search_keywords_queue"]:
        state["search_keywords_queue"].append(new_kw)

    if res_json.get("verdict") == "ACCEPT_CANDIDATE" and saturn_ok:
        state["g_screen_ms2"] = cand_g_scr
        state["accepted_upgrades"].append(
            f"Cycle #{cycle_num} ({target['id']}): {res_json.get('proposed_single_refinement', '')[:140]}"
        )
    save_state(state)

    report_path = f"history/report_cycle_{cycle_num}_{safe_id}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# Loop Cycle #{cycle_num}: {target['name']} (`{target['id']}`)\n")
        f.write(f"*Mirror: `{used_mirror}` | Model: `{model_used}` | Rows: `{total_rows}` | Saturn Safe: `{saturn_ok}`*\n\n")
        f.write(f"## 1. Columns & Units Identified\n{res_json.get('columns_identified', '')}\n\n")
        f.write(f"## 2. Quantitative Physics Assessment\n{res_json.get('quantitative_assessment', '')}\n\n")
        f.write(f"## 3. Single Refinement & Verdict (`{res_json.get('verdict')}`)\n")
        f.write(f"{res_json.get('proposed_single_refinement', '')}\n")

    append_master_summary(cycle_num, target["id"], target["name"], model_used, total_rows, res_json)

    with open(HISTORY_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "cycle": cycle_num,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "vizier_id": target["id"],
            "dataset": target["name"],
            "model": model_used,
            "rows": total_rows,
            "verdict": res_json.get("verdict"),
            "saturn_safe": saturn_ok,
            "report": report_path,
        }) + "\n")

    print(f"SUCCESS: Cycle #{cycle_num} completed via {model_used} -> {report_path}")
    return True

def main():
    # Clear GOOGLE_API_KEY if present in environment so GEMINI_API_KEY always wins
    os.environ.pop("GOOGLE_API_KEY", None)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("FATAL: GEMINI_API_KEY is empty in GitHub Secrets!")
        sys.exit(1)

    for i in range(CYCLES_PER_RUN):
        print(f"\n================ BURST CYCLE {i+1} OF {CYCLES_PER_RUN} ================")
        try:
            cont = run_single_cycle(api_key)
            if not cont:
                break
        except Exception as e:
            print(f"Burst cycle {i+1} stopped (all earlier cycles in this burst are safely saved!): {e}")
            if i == 0:
                sys.exit(1)  # Surface error in GitHub Actions if the very first call fails
            break
        if i < CYCLES_PER_RUN - 1:
            time.sleep(5)

if __name__ == "__main__":
    main()
