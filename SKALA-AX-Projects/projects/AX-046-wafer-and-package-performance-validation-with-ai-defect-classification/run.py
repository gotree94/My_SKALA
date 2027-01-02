from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    print("  결함분포:", r["defect_distribution"])
    for w in r["wafers"]:
        print(f"  {w['wafer']}: 수율 {w['yield_pct']}%")
