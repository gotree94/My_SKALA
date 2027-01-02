from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for x in r["items"]:
        print(f"  {x['equipment']}: 건전성 {x['health_score']} / {x['risk_level']} / {x['action']}")
