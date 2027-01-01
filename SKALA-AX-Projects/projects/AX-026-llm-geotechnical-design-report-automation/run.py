from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["report"]["title"])
    print(f"판정: {r['overall']} / qa권고={r['qa_recommend_kpa']}kPa / 침하={r['predicted_settlement_mm']}mm / N설계={r['n_design']}")
    for a in r["actions"]:
        print(f" - {a}")
