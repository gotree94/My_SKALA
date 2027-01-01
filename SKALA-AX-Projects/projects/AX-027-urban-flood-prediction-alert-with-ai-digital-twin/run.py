from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for z in r["zones"][:4]:
        print(f"  {z['rank']}. {z['zone']}: 침수심 {z['flood_depth_cm']}cm / {z['risk_level']} / {z['alert']}")
