from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for e in r["events"][:4]:
        print(f"  {e['rank']}. {e['forklift']}-{e['pedestrian']}: {e['risk_level']} ({e['risk_score']}점, {e['distance_m']}m, TTC={e['ttc_s']})")
