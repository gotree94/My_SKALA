from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for req in r["requirements"]:
        print(f"  {req['req_id']} {req['name']}: {req['pass_count']}/{req['case_count']} pass")
