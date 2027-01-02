from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    for f in r["frames"]:
        print(f"  {f['id']} {f['name']}: {f['risk_level']} / 인원{f['person_count']}, 헬멧위반{f['helmet_violations']}, 침입{f['intrusion']}, 화재{f['fire_detected']}")
