from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for rec in r["recommendations"]:
        print(f"  {rec['rank']}. {rec['name']} ({rec['score']}점)")
    p = r["profile"]
    print(f"  프로파일: 총 {p['total_time_s']}s, 가속 {p['t_acc_s']}s, 등속 {p['t_const_s']}s")
