from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for v in r["variants"]:
        print(f"  {v['variant']}: score={v['score']} mass={v['mass_g']}g SF={v['safety_factor']} stress={v['est_max_stress_mpa']}MPa")
