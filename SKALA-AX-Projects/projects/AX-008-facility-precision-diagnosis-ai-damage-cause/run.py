from src.engine import run
from pathlib import Path
BASE=Path(__file__).resolve().parent
if __name__=='__main__':
    r=run(str(BASE/'data/sample_input.json'), str(BASE/'output'))
    print(r['summary_ko'])
    for i in r['items']: print(f"  {i['component']}: {i['primary_cause']} / {i['severity']}")
