import os, sys, json
from datetime import datetime, timezone
import pandas as pd
from astroquery.vizier import Vizier
from google import genai

os.makedirs("data", exist_ok=True)
os.makedirs("history", exist_ok=True)
HISTORY_PATH = "history/loop_history.jsonl"

G_SCREEN = 10**(-9.0166)  # 9.625e-10 m/s^2

# Verified VizieR rotation-curve tables with exact sub-table paths
CATALOG_QUEUE = [
    {
        "id": "J/AJ/149/180",
        "tables": ["J/AJ/149/180/galaxies", "J/AJ/149/180/rotdmbar"],
        "name": "LITTLE_THINGS_Dwarfs_Oh2015",
    },
    {
        "id": "J/A+A/370/765",
        "tables": ["J/A+A/370/765/table4"],
        "name": "Ursa_Major_Spirals_Verheijen2001",
    },
    {
        "id": "J/AJ/136/2563",
        "tables": ["J/AJ/136/2563/table1"],
        "name": "THINGS_Nearby_Galaxies_Walter2008",
    },
]

VIZIER_SERVERS = [
    "vizier.cfa.harvard.edu",
    "vizier.cds.unistra.fr",
    "vizier.nao.ac.jp",
    "vizier.idia.ac.za",
]

CANDIDATE_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-flash-latest",
]

def ensure_history():
    if not os.path.exists(HISTORY_PATH):
        baseline = {
            "cycle": 0,
            "dataset": "SPARC_LTG_175",
            "vizier_id": "J/AJ/152/157",
            "n_points": 3389,
            "oos_rmse_kms": 22.29,
            "status": "BASELINE_FROZEN",
        }
        with open(HISTORY_PATH, "w", encoding="utf-8") as f:
            f.write(json.dumps(baseline) + "\n")

def load_tested_ids():
    ensure_history()
    tested = set()
    with open(HISTORY_PATH, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("{"):
                tested.add(json.loads(s).get("vizier_id", ""))
    return tested

def fetch_via_astroquery(cat_entry):
    last_err = None
    for srv in VIZIER_SERVERS:
        try:
            print(f"Querying VizieR mirror [{srv}] for {cat_entry['id']}...")
            v = Vizier(columns=["*"], row_limit=2500, vizier_server=srv, timeout=60)
            cat_list = v.get_catalogs(cat_entry["tables"])
            if len(cat_list) > 0:
                dfs = []
                for tbl_name in cat_list.keys():
                    df_t = cat_list[tbl_name].to_pandas()
                    df_t["_source_table"] = tbl_name
                    dfs.append((tbl_name, df_t))
                return dfs, srv
        except Exception as e:
            print(f"Mirror {srv} failed: {e}")
            last_err = e
    raise RuntimeError(f"All VizieR mirrors failed for {cat_entry['id']}: {last_err}")

def call_gemini_with_fallback(api_key, prompt):
    client = genai.Client(api_key=api_key)
    last_err = None
    for m_name in CANDIDATE_MODELS:
        try:
            print(f"Calling Gemini model: {m_name}...")
            resp = client.models.generate_content(model=m_name, contents=prompt)
            if resp and resp.text:
                return resp.text, m_name
        except Exception as e:
            print(f"Model {m_name} error: {e}")
            last_err = e
    raise RuntimeError(f"All Gemini models failed: {last_err}")

def run_next_cycle():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("FATAL: GEMINI_API_KEY secret is empty! Check Settings -> Secrets -> Actions.")
        sys.exit(1)

    tested = load_tested_ids()
    target = next((c for c in CATALOG_QUEUE if c["id"] not in tested), None)
    if not target:
        print("All queued catalogues tested!")
        return

    dfs, used_mirror = fetch_via_astroquery(target)
    safe_name = target["id"].replace("/", "_").replace("+", "p")

    preview_blocks = []
    total_rows = 0
    for tbl_name, df_t in dfs:
        t_clean = tbl_name.replace("/", "_").replace("+", "p")
        df_t.to_csv(f"data/{t_clean}.csv", index=False)
        total_rows += len(df_t)
        preview_blocks.append(
            f"### Table: {tbl_name} (rows={len(df_t)}, cols={list(df_t.columns)})\n"
            + df_t.head(25).to_csv(index=False)
        )

    preview_text = "\n\n".join(preview_blocks)

    prompt = f"""
You are our strict anti-overfitting Astrophysics Critic testing our Screened 3D Cored-Sphere Echo equation:
V_tot^2(R) = V_bar^2(R) + sqrt(G * M_atoms * g_dag) * [1 - (Rc/R)*arctan(R/Rc)] * exp(-g_bar / g_screen)
with frozen constants g_dag = 1.288e-10 m/s^2, g_screen = 9.625e-10 m/s^2, kappa = 0.5492, zero dark matter.

NOTE FOR J/AJ/149/180 (Oh+ 2015 LITTLE THINGS): R and V in rotdmbar are scaled by R0.3 (kpc) and V0.3 (km/s), so physical R_kpc = R * R0.3 and V_kms = V * V0.3!

Data crawled from VizieR ({used_mirror}) for {target['id']} ({target['name']}):
{preview_text}

Tasks:
1. Identify the exact radius, velocity, and baryonic/mass columns across the fetched table(s) and check unit scaling.
2. Evaluate how our frozen 3D Sphere Echo equation applies to these galaxies and flag any missing baryonic components (e.g. separate gas/stellar curves).
3. Propose AT MOST ONE physically motivated refinement (zero per-galaxy dark matter halos) and confirm whether it passes the Saturn Cassini safety check.
Keep your report clear, quantitative, and in UK English.
"""
    report_text, used_model = call_gemini_with_fallback(api_key, prompt)

    cycle_num = len(tested)
    summary_path = f"history/report_cycle_{cycle_num}_{safe_name}.md"
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"# Loop Cycle #{cycle_num}: {target['name']} ({target['id']})\n")
        f.write(f"*Mirror: `{used_mirror}` | Model: `{used_model}` | Total rows saved: `{total_rows}`*\n\n")
        f.write(report_text)

    record = {
        "cycle": cycle_num,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": target["name"],
        "vizier_id": target["id"],
        "mirror": used_mirror,
        "model": used_model,
        "rows_downloaded": total_rows,
        "saturn_safe": (6.462e-5 / G_SCREEN) > 100.0,
        "report_file": summary_path,
    }
    with open(HISTORY_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print(f"SUCCESS: Saved {summary_path} ({total_rows} rows).")

if __name__ == "__main__":
    run_next_cycle()
