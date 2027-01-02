from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for f in r["faults"]:
        print(f"  {f['ts']} {f['stream']} {f['code']}: {f['kind']}")
