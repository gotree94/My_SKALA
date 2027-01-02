from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for a in r["assessments"]:
        print(f"  {a['task_id']}: {a['risk_level']}({a['risk_score']}점) / 유사 {a['matched_cases'][0]['case_id']} ({a['matched_cases'][0]['similarity']})")
