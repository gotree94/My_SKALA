from __future__ import annotations
import argparse, sys
from pathlib import Path
BASE=Path(__file__).resolve().parent; sys.path.insert(0,str(BASE))
from src.model import FloorInput
from src.engine import generate
from src.report import write_reports

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',default=str(BASE/'data/sample_input.json')); ap.add_argument('--out',default=str(BASE/'output'))
    a=ap.parse_args(); inp=FloorInput.from_json(a.input); cands=generate(inp); write_reports(inp,cands,a.out)
    print(f"층: {inp.name} | 후보 {len(cands)}개")
    for c in cands: print(f"  {c['name']} | 점수 {c['metrics']['score']} | 인접성 {c['metrics']['adjacency_score']} | 동선 {c['metrics']['circulation_index']}")
    print(f"최우선: {cands[0]['name']}")
if __name__=='__main__': main()
