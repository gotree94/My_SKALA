from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for z in r["zones"]:
        picks = ", ".join(f"{p['sensor']}x{p['qty']}" for p in z["picks"]) or "-"
        print(f"  {z['zone']}: 커버리지 {z['coverage_pct']}% / {picks} / 사각지대 {z['blind_spots']}")
