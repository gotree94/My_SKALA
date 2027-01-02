from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for x in r["valves"]:
        print(f"  {x['rank']}. {x['tag']}: {x['risk_level']}({x['risk_score']}점, 오차{x['error_pct']:+}%, 보정{x['calib_offset_pct']:+})")
