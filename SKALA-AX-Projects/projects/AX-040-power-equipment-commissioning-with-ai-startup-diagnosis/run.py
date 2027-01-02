from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for c in r["checks"]:
        if c["status"] != "합격" or "근접" in c["note"]:
            print(f"  {c['id']} {c['item']}: {c['status']} ({c['dev_pct']}%) - {c['note']}")
