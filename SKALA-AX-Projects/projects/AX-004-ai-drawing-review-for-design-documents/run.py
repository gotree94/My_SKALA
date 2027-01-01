from __future__ import annotations
import argparse, sys
from pathlib import Path
BASE = Path(__file__).resolve().parent; sys.path.insert(0, str(BASE))
from src.model import ProjectInput
from src.engine import review
from src.report import write_reports

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(BASE/"data/sample_input.json"))
    ap.add_argument("--out", default=str(BASE/"output"))
    a = ap.parse_args()
    p = ProjectInput.from_json(a.input)
    r = review(p)
    write_reports(r, a.out)
    print(f"프로젝트: {r['project_name']} | 점수 {r['score']}/100 | 이슈 {r['stats']['issues']}건")
    for i in r['issues'][:6]: print(f"  [{i['severity']}] {i['message']}")
    print(f"산출물: {a.out}/report.html, report.md, results.json")
if __name__ == "__main__": main()
