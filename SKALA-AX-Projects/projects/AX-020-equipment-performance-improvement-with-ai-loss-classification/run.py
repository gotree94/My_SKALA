from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    print(f"  A={r['availability_pct']}% P={r['performance_pct']}% Q={r['quality_pct']}% OEE={r['oee_pct']}%")
    for l in r["losses"][:3]:
        print(f"  - {l['type']} ({l['category']}): {l['minutes']}분 -> {l['action']}")
