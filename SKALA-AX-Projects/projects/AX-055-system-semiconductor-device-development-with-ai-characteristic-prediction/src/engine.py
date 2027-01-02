from __future__ import annotations
import json, math
from pathlib import Path

Q = 1.602e-19
EPS_OX = 3.45e-13  # F/cm
EPS_SI = 1.04e-12
NI = 1.0e10


def predict(d: dict) -> dict:
    tox_nm = float(d.get("tox_nm", 5.0))
    l_nm = float(d.get("l_nm", 45.0))
    w_nm = float(d.get("w_nm", 1000.0))
    nsub = float(d.get("nsub_cm3", 1e17))
    vdd = float(d.get("vdd_v", 1.0))
    cox = EPS_OX / (tox_nm * 1e-7)
    phi_f = 0.0259 * math.log(nsub / NI)
    vt = 0.35 + 0.06 * (tox_nm - 5.0) + 0.05 * math.log10(nsub / 1e17)
    beta = 5.0e-4 * (w_nm / l_nm)
    ion = beta * ((vdd - vt) ** 2) / 2 * 1e3  # mA
    ioff = 1e-9 * math.exp((vt - 0.45) / 0.08) * (w_nm / 1000.0)
    ss = 60 + 0.6 * tox_nm
    vt_spec = d.get("vt_spec", [0.3, 0.8])
    ion_min = float(d.get("ion_min_ma", 100.0))
    ioff_max = float(d.get("ioff_max_ua", 1.0))
    ok = (vt_spec[0] <= vt <= vt_spec[1]) and (ion >= ion_min) and (ioff * 1e6 <= ioff_max)
    return {
        "name": d.get("name"), "tox_nm": tox_nm, "l_nm": l_nm, "w_nm": w_nm,
        "cox_f_cm2": round(cox, 8), "phi_f_v": round(phi_f, 3),
        "vt_v": round(vt, 3), "ion_ma": round(ion, 1),
        "ioff_ua": round(ioff * 1e6, 4), "ss_mv_dec": round(ss, 1),
        "spec_ok": ok,
    }


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    devices = [predict(d) for d in data.get("devices", [])]
    ok_cnt = sum(1 for x in devices if x["spec_ok"])
    result = {
        "project": data.get("project", ""), "device_count": len(devices),
        "spec_pass_count": ok_cnt, "devices": devices,
        "summary_ko": f"{data.get('project','')} 소자 특성예측: {len(devices)}개 후보 중 규격 충족 {ok_cnt}개.",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    tr = "".join(
        f"<tr><td>{x['name']}</td><td>{x['tox_nm']}nm</td><td>{x['l_nm']}nm</td><td>{x['vt_v']}V</td><td>{x['ion_ma']}mA</td><td>{x['ioff_ua']}μA</td><td>{x['ss_mv_dec']}</td><td>{'충족' if x['spec_ok'] else '미달'}</td></tr>"
        for x in devices
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-055 소자특성 예측</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-055 · 시스템반도체 소자 특성예측</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>소자</th><th>산화막</th><th>게이트길이</th><th>Vt</th><th>Ion</th><th>Ioff</th><th>SS</th><th>규격</th></tr></thead><tbody>{tr}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-055 소자 특성예측 리포트", "", f"- 요약: {result['summary_ko']}", "", "| 소자 | Tox | Lg | Vt(V) | Ion(mA) | Ioff(μA) | SS | 규격 |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for x in devices:
        md.append(f"| {x['name']} | {x['tox_nm']} | {x['l_nm']} | {x['vt_v']} | {x['ion_ma']} | {x['ioff_ua']} | {x['ss_mv_dec']} | {'충족' if x['spec_ok'] else '미달'} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
