from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(f"{r['title']}: 모듈 {r['module_count']}개, 퀴즈 {len(r['quiz'])}문항")
