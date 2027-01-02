from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for s in r["scenarios"]:
        print(f"  {s['rank']}. {s['id']} {s['unit']}: {s['risk_score']}점/{s['risk_level']} / {s['predicted_accident']}")
