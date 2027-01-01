from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for t in r["tag_results"]:
        print(f"  {t['name']}: {t['status']} (알람 {len(t['alerts'])}건)")
    print(f"HMI 섹션: {[s['section'] for s in r['layout']['sections']]}")
