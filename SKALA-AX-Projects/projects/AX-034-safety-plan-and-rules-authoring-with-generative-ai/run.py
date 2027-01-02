from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(f"{r['project']}: {len(r['sections'])}개 장, {r['trade_count']}개 공종, 수칙 {r['rule_count']}개, 체크리스트 {len(r['checklist'])}개")
