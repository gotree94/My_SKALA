from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for p in r["parameters"]:
        print(f"  {p['param']}: PM후편차 {p['delta_after']:+.2f}, 보정 {p['correction']:+.2f} -> {p['status']}")
