from __future__ import annotations
from dataclasses import dataclass, asdict
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

@dataclass
class Detection:
    image: str
    component: str
    crack_pixels: int
    crack_ratio_pct: float
    est_length_px: float
    est_max_width_px: float
    severity: str
    recommendation: str
    overlay: str
    def to_dict(self): return asdict(self)

def _make_sample(path: str):
    img = Image.new('L',(320,220), 185)
    d = ImageDraw.Draw(img)
    # simulated cracks
    d.line([(30,40),(280,70)], fill=60, width=2)
    d.line([(80,160),(260,120),(300,150)], fill=45, width=3)
    d.line([(150,20),(160,200)], fill=70, width=1)
    # noise/texture
    rng=np.random.default_rng(0)
    arr=np.array(img).astype(np.float32)
    arr = arr + rng.normal(0,6,arr.shape)
    arr=np.clip(arr,0,255).astype(np.uint8)
    Image.fromarray(arr,'L').save(path)

def detect(image_path: str, meta: dict, out_overlay: str) -> Detection:
    img = Image.open(image_path).convert('L')
    arr = np.array(img).astype(np.float32)
    # dark line emphasis: local threshold vs blurred background
    blur = np.array(img.filter(ImageFilter.GaussianBlur(radius=2))).astype(np.float32)
    mask = (blur - arr) > 18  # darker than surroundings
    # thin structure-ish cleanup
    # remove tiny speckles
    from scipy import ndimage as ndi
    try:
        labeled, n = ndi.label(mask)
        sizes = np.bincount(labeled.ravel())
        keep = sizes > 30
        keep[0]=False
        mask = keep[labeled]
        skel = mask  # cheap fallback; enough for prototype
        dist = ndi.distance_transform_edt(mask)
        est_max_width = float(dist.max()*2) if mask.any() else 0.0
    except Exception:
        # fallback without scipy
        skel = mask
        est_max_width = 3.0 if mask.any() else 0.0
    crack_pixels = int(skel.sum())
    ratio = crack_pixels / skel.size * 100
    est_length = float(crack_pixels)  # pixel proxy
    if ratio < 0.2 and est_max_width < 2: sev='A(경미)'; rec='정기 관찰 및 재촬영 비교'
    elif ratio < 0.8 and est_max_width < 4: sev='B(보통)'; rec='균열 폭/길이 기록 후 6개월 주기 모니터링'
    elif ratio < 2.0: sev='C(주의)'; rec='원인 조사 및 보수계획 수립(주입/표면보수)'
    else: sev='D(심각)'; rec='즉시 정밀안전점검 및 구조영향 검토'

    overlay = Image.open(image_path).convert('RGB')
    ov = np.array(overlay)
    ov[mask] = [255, 40, 40]
    Image.fromarray(ov).save(out_overlay)
    return Detection(Path(image_path).name, meta.get('component','미상'), crack_pixels, round(ratio,3), round(est_length,1), round(est_max_width,2), sev, rec, Path(out_overlay).name)

def run_batch(input_json: str, out_dir: str):
    inp=json.loads(Path(input_json).read_text(encoding='utf-8'))
    out=Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    base=Path(input_json).parent
    results=[]
    for item in inp['images']:
        img_path = base / item['file']
        if not img_path.exists() and item.get('generate_sample'):
            _make_sample(str(img_path))
        elif not img_path.exists():
            raise FileNotFoundError(img_path)
        res = detect(str(img_path), item, str(out/("overlay_"+Path(item['file']).name)))
        results.append(res.to_dict())
    summary = {"facility": inp.get('facility',''), "count": len(results), "results": results,
               "summary_ko": f"{len(results)}개 이미지에서 균열 후보를 탐지했습니다. 주의/심각 등급은 {[r['component'] for r in results if r['severity'].startswith(('C','D'))]} 입니다."}
    (out/'results.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    # report
    rows="".join(f"<tr><td>{r['component']}</td><td>{r['image']}</td><td>{r['crack_ratio_pct']}%</td><td>{r['est_max_width_px']}</td><td>{r['severity']}</td><td>{r['recommendation']}</td></tr>" for r in results)
    imgs="".join(f"<div class='card'><h3>{r['component']} ({r['image']})</h3><img src='{r['overlay']}' style='max-width:420px;width:100%'></div>" for r in results)
    (out/'report.html').write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-007 균열 탐지</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}.card{{display:inline-block;margin:8px;vertical-align:top}}</style></head>
<body><h1>AX-007 · 외관 균열 탐지</h1><p>{summary['facility']}</p><p>{summary['summary_ko']}</p>
<table><thead><tr><th>부재</th><th>이미지</th><th>균열비율</th><th>최대폭(px)</th><th>등급</th><th>권고</th></tr></thead><tbody>{rows}</tbody></table>{imgs}</body></html>""", encoding='utf-8')
    md=["# AX-007 균열 탐지 리포트","",f"- 시설물: {summary['facility']}",f"- 요약: {summary['summary_ko']}","", "| 부재 | 이미지 | 균열비율(%) | 최대폭(px) | 등급 | 권고 |","|---|---|---:|---:|---|---|"]
    for r in results: md.append(f"| {r['component']} | {r['image']} | {r['crack_ratio_pct']} | {r['est_max_width_px']} | {r['severity']} | {r['recommendation']} |")
    (out/'report.md').write_text("\n".join(md)+"\n",encoding='utf-8')
    return summary
