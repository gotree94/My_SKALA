from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for g in r["groups"]:
        print(f"  {g['lot']}({g['temp_c']}°C): AF={g['af']}, 사용수명 {g['mttf_use_years']}년 -> {'충족' if g['meets_target'] else '미달'}")
