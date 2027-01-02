from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for t in r["tasks"]:
        print(f"  {t['id']} {t['name']}: {t['risk_score']} / {t['level']}")
