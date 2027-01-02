from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for s in r["steps"]:
        print(f"  {s['step']}: 이상 {s['anomaly_count']}건 / 의심 {s['suspect_variable']} / {s['action']}")
