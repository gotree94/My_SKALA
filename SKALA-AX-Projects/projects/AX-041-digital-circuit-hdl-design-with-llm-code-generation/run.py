from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for x in r["circuits"]:
        print(f"  {x['name']}({x['kind']}): 정적={'OK' if x['static_check']['ok'] else 'FAIL'}, 기능={'OK' if x['model_check']['ok'] else 'FAIL'}")
