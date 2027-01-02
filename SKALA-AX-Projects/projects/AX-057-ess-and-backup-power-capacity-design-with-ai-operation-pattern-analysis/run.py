from pathlib import Path
from src.engine import run

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    r = run(str(BASE / "data" / "sample_input.json"), str(BASE / "output"))
    print(r["summary_ko"])
    print(f"  부하율 {r['load_factor']} / 백업에너지 {r['backup_energy_kwh']}kWh / 피크저감 {r['peak_shave_energy_kwh']}kWh / PCS {r['pcs_power_kw']}kW")
