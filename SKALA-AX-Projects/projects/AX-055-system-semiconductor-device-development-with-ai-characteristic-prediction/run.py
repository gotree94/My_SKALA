from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for x in r["devices"]:
        print(f"  {x['name']}: Vt={x['vt_v']}V, Ion={x['ion_ma']}mA, Ioff={x['ioff_ua']}μA, SS={x['ss_mv_dec']} -> {'충족' if x['spec_ok'] else '미달'}")
