from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for p in r["paths"]:
        print(f"  {p['path']}: 데이터 {p['data_path_ns']}ns / 슬랙 {p['slack_ns']}ns -> {'충족' if p['met'] else '위반'}")
