from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for a in r["areas"]:
        print(f"  {a['area_id']} {a['area']}: {a['compliance_rate']}% / {a['verdict']} / 부적합 {len(a['findings'])}건")
