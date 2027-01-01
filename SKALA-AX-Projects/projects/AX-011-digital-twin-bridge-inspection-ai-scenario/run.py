from src.engine import run
from pathlib import Path
BASE=Path(__file__).resolve().parent
if __name__=='__main__':
    r=run(str(BASE/'data/sample_input.json'), str(BASE/'output'))
    print(r['summary_ko'])
    for c in r['components']: print(f"  {c['order']}. {c['name']} {c['priority']} ({c['risk_score']})")
