from __future__ import annotations
import argparse, sys
from pathlib import Path
BASE=Path(__file__).resolve().parent; sys.path.insert(0,str(BASE))
from src.model import ProjectInput
from src.engine import analyze
from src.report import write_reports

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',default=str(BASE/'data/sample_input.json')); ap.add_argument('--out',default=str(BASE/'output'))
    a=ap.parse_args(); inp=ProjectInput.from_json(a.input); r=analyze(inp); write_reports(r,a.out)
    print(f"시설물: {r['facility_name']} | 평균 열화지수 {r['average_index']}")
    for c in r['components']: print(f"  {c['name']}: 등급 {c['grade']} / 잔여수명 {c['remaining_life_years']}년 / {c['priority']}")
    print(f"산출물: {a.out}/report.html, report.md, results.json")
if __name__=='__main__': main()
