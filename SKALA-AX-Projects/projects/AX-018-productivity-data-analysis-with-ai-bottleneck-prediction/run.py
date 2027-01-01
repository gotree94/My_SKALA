from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for p in r["processes"]:
        print(f"  {p['rank']}. {p['name']} 점수={p['bottleneck_score']} cycle={p['cycle_sec']}s")
