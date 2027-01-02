from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for rec in r["recommendations"]:
        print(f"  {rec['rank']}. {rec['mechanism']} ({rec['score']}점) - {rec['notes']}")
