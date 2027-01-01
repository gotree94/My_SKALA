from src.engine import run
from pathlib import Path
BASE=Path(__file__).resolve().parent
if __name__=='__main__':
    r=run(str(BASE/'data/sample_input.json'), str(BASE/'output'))
    print(r['summary_ko'])
    for i in r['items'][:4]: print(f"  {i['name']}: {i['priority_grade']}({i['priority_score']}) 연간편성={'Y' if i['in_annual_plan'] else 'N'}")
