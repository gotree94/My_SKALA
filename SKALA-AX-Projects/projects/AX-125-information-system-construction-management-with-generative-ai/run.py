from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for p in r["phases"]:
        print(f"  {p['id']} {p['name']}: {p['status']} ({p['progress_pct']}%)")
