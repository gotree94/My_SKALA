from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for c in r["cases"]:
        print(f"  {c['name']}: stress {c['pred_stress_mpa']}MPa (err {c['stress_error_pct']}%) defl {c['pred_deflection_mm']}mm SF={c['safety_factor_pred']} => {c['verdict']}")
