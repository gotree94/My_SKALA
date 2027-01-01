from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for t in r["tasks"]:
        print(f" - {t['task_id']} {t['task_name']}: {t['overall_level']} (최대 {t['max_risk_score']}, 위험요인 {t['hazard_count']}건)")
