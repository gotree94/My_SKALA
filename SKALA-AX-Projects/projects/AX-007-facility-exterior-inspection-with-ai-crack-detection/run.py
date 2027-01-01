from __future__ import annotations
import argparse
from pathlib import Path
from src.detector import run_batch
BASE=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',default=str(BASE/'data/sample_input.json')); ap.add_argument('--out',default=str(BASE/'output'))
    a=ap.parse_args(); r=run_batch(a.input,a.out)
    print(f"시설물: {r['facility']} | 이미지 {r['count']}개")
    for x in r['results']: print(f"  {x['component']}: {x['severity']} / 균열비율 {x['crack_ratio_pct']}% / 최대폭 {x['est_max_width_px']}px")
if __name__=='__main__': main()
