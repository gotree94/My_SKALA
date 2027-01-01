from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for f in r["findings"][:5]:
        print(f"  [{f['severity']}] {f['device']} - {f['issue']} ({f['count']}건) -> {f['action']}")
