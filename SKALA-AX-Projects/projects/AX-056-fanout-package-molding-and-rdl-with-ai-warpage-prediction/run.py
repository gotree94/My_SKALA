from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for x in r["cases"]:
        print(f"  {x['case']}: ΔCTE={x['delta_cte_ppm']}ppm, 예측휨 {x['warpage_um']}μm / {x['status']}")
