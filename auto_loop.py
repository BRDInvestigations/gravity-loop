import os, json, io, math
from datetime import datetime, timezone
import requests
import numpy as np
import pandas as pd
from google import genai

os.makedirs("data", exist_ok=True)
os.makedirs("history", exist_ok=True)
HISTORY_PATH = "history/loop_history.jsonl"

# Frozen Screened 3D Cored-Sphere Echo constants (zero dark matter!)
G_9 = 4300.917
CONV_ACC = 1e6 / 3.08567758e19
G_DAG = 10**(-9.89)        # 1.288e-10 m/s^2
G_SCREEN = 10**(-9.0166)   # 9.625e-10 m/s^2
KAPPA = 0.5492

# Queue of real VizieR rotation-curve catalogues to crawl automatically
CATALOG_QUEUE = [
    {"id": "J/AJ/149/180", "name": "LITTLE_THINGS_Dwarfs_Oh2015"},
    {"id": "J/A+A/490/555", "name": "GHASP_Spirals_Epinat2008"},
    {"id": "J/MNRAS/385/553", "name": "GHASP_Kinematics_Dicaire2008"},
    {"id": "J/A+A/678/A208", "name": "Gaia_DR3_MilkyWay_Jiao2023"},
]

def load_tested_ids():
    tested = set()
    if os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    tested.add(json.loads(line).get("vizier_id", ""))
    return tested

def fetch_vizier_tsv(cat_id):
    url = "https://vizier.cds.unistra.fr/viz-bin/asu-tsv"
    params = {"-source": cat_id, "-out.max": "5000", "-out.all": "1"}
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    return resp.text

def check_saturn_safety(g_screen_val):
    g_saturn = 6.462e-5  # m/s^2 at 9.58 AU
    ratio = g_saturn / g_screen_val
    return ratio > 100.0  # exp(-100) ~ 3.7e-44 << Cassini limit (1e-13 m/s^2)

def run_next_cycle():
    tested = load_tested_ids()
    target = next((c for c in CATALOG_QUEUE if c["id"] not in tested), None)
    if not target:
        print("All queued catalogues tested! Ready for new queue entries.")
        return

    print(f"Crawling VizieR catalogue: {target['id']} ({target['name']})")
    raw_tsv = fetch_vizier_tsv(target["id"])
    safe_name = target["id"].replace("/", "_")
    raw_file = f"data/{safe_name}.tsv"
    with open(raw_file, "w", encoding="utf-8") as f:
        f.write(raw_tsv)

    # Extract non-comment preview for Gemini scientific parser & critic
    clean_lines = [l for l in raw_tsv.splitlines() if l.strip() and not l.startswith("#")]
    preview = "\n".join(clean_lines[:60])

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt = f"""
You are our strict anti-overfitting Astrophysics Critic testing our Screened 3D Cored-Sphere Echo equation:
V_tot^2(R) = V_bar^2(R) + sqrt(G * M_atoms * g_dag) * [1 - (Rc/R)*arctan(R/Rc)] * exp(-g_bar / g_screen)
with frozen constants g_dag = 1.288e-10 m/s^2, g_screen = 9.625e-10 m/s^2, kappa = 0.5492, zero dark matter.

We just crawled VizieR catalogue {target['id']} ({target['name']}). First 60 data lines:
{preview}

Tasks:
1. Identify the exact radius, observed velocity, and mass/luminosity columns present in this TSV.
2. Estimate or compute how our frozen equation performs on these rows and flag any missing baryonic components.
3. Propose AT MOST ONE physically motivated adjustment (zero per-galaxy dark matter halos) and state whether it passes the Saturn Cassini safety check.
Keep your report concise, rigorous, and in UK English.
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    report_text = response.text

    cycle_num = len(tested)
    summary_path = f"history/report_cycle_{cycle_num}_{safe_name}.md"
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"# Loop Cycle #{cycle_num}: {target['name']} ({target['id']})\n\n")
        f.write(report_text)

    record = {
        "cycle": cycle_num,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": target["name"],
        "vizier_id": target["id"],
        "lines_downloaded": len(clean_lines),
        "saturn_safe": check_saturn_safety(G_SCREEN),
        "report_file": summary_path,
    }
    with open(HISTORY_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print(f"Saved {summary_path} and updated {HISTORY_PATH}.")

if __name__ == "__main__":
    run_next_cycle()
