from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for n in r["nodes"]:
        print(f"  {n['node']}: 수집 {n['rate_pct']}% / 지연 {n['avg_delay_ms']}ms / {n['status']}")
