from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for s in r["schedule"]:
        print(f"  {s['rank']}. {s['lot']}({s['recipe']}): {s['start']}~{s['finish']}h, 납기 {s['due_hour']}h, 지연 {s['late_hours']}h")
