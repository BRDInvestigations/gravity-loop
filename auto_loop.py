import os, sys, json
from datetime import datetime, timezone
import requests
from google import genai

os.makedirs("data", exist_ok=True)
os.makedirs("history", exist_ok=True)
HISTORY_PATH = "history/loop_history.jsonl"

G_SCREEN = 10**(-9.0166)  # 9.625e-10 m/s^2

CATALOG_QUEUE = [
    {"id": "J/AJ/149/180", "name": "LITTLE_THINGS_Dwarfs_Oh2015"},
    {"id": "J/A+A/490/555", "name": "GHASP_Spirals_Epinat2008"},
    {"id": "J/MNRAS/385/553", "name": "GHASP_Kinematics_Dicaire2008"},
    {"id": "J/A+A/678/A208", "name": "Gaia_DR3_MilkyWay_Jiao2023"},
]

VIZIER_MIRRORS = [
    "https://vizier.cds.unistra.fr/viz-bin/asu-tsv",
    "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv",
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

def fetch_vizier_tsv(cat_id):
    params = {"-source": cat_id, "-out.max": "2000", "-out.all": "1"}
    last_err = None
    for url in VIZIER_MIRRORS:
        try:
            print(f"Trying mirror: {url} for {cat_id}...")
            resp = requests.get(url, params=params, timeout=45)
            resp.raise_for_status()
            if len(resp.text.strip()) > 50:
                return resp.text
        except Exception as e:
            print(f"Mirror {url} failed: {e}")
            last_err = e
    raise RuntimeError(f"All VizieR mirrors failed: {last_err}")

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
            print(f"Model {m_name} returned error: {e}")
            last_err = e
    raise RuntimeError(f"All candidate Gemini models failed: {last_err}")

def run_next_cycle():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("FATAL ERROR: GEMINI_API_KEY secret is empty or missing! Check Settings -> Secrets -> Actions.")
        sys.exit(1)

    tested = load_tested_ids()
    target = next((c for c in CATALOG_QUEUE if c["id"] not in tested), None)
    if not target:
        print("All queued catalogues tested!")
        return

    raw_tsv = fetch_vizier_tsv(target["id"])
    safe_name = target["id"].replace("/", "_")
    with open(f"data/{safe_name}.tsv", "w", encoding="utf-8") as f:
        f.write(raw_tsv)

    clean_lines = [l for l in raw_tsv.splitlines() if l.strip() and not l.startswith("#")]
    preview = "\n".join(clean_lines[:55])

    prompt = f"""
You are our strict anti-overfitting Astrophysics Critic testing our Screened 3D Cored-Sphere Echo equation:
V_tot^2(R) = V_bar^2(R) + sqrt(G * M_atoms * g_dag) * [1 - (Rc/R)*arctan(R/Rc)] * exp(-g_bar / g_screen)
with frozen constants g_dag = 1.288e-10 m/s^2, g_screen = 9.625e-10 m/s^2, kappa = 0.5492, zero dark matter.

We just crawled VizieR catalogue {target['id']} ({target['name']}). First 55 data lines:
{preview}

Tasks:
1. Identify the exact radius, observed velocity, and mass/luminosity columns present in this TSV.
2. Estimate how our frozen equation performs on these rows and flag any missing baryonic components.
3. Propose AT MOST ONE physically motivated adjustment (zero per-galaxy dark matter halos) and verify it passes the Saturn Cassini safety check.
Keep your report concise, rigorous, and in UK English.
"""
    report_text, used_model = call_gemini_with_fallback(api_key, prompt)

    cycle_num = len(tested)
    summary_path = f"history/report_cycle_{cycle_num}_{safe_name}.md"
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(f"# Loop Cycle #{cycle_num}: {target['name']} ({target['id']})\n")
        f.write(f"*Model used: `{used_model}`*\n\n{report_text}")

    record = {
        "cycle": cycle_num,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": target["name"],
        "vizier_id": target["id"],
        "model": used_model,
        "lines_downloaded": len(clean_lines),
        "saturn_safe": (6.462e-5 / G_SCREEN) > 100.0,
        "report_file": summary_path,
    }
    with open(HISTORY_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    print(f"SUCCESS: Saved {summary_path}")

if __name__ == "__main__":
    run_next_cycle()
