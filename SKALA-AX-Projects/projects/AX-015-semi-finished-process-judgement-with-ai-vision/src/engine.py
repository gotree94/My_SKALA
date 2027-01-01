from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _make_sample(path: str, kind: str):
    rng = np.random.default_rng(abs(hash(kind)) % (2**32))
    img = Image.new("L", (240, 160), 210)
    d = ImageDraw.Draw(img)
    # base product area
    d.rectangle([30, 30, 210, 130], fill=170, outline=120)
    if kind == "scratch":
        d.line([(45, 60), (195, 100)], fill=35, width=4)
        d.line([(60, 110), (170, 70)], fill=45, width=2)
    elif kind == "spot":
        d.ellipse([115, 68, 160, 112], fill=30)
    elif kind == "underfill":
        img = Image.new("L", (240, 160), 210)
        d = ImageDraw.Draw(img)
        d.rectangle([70, 60, 145, 100], fill=170, outline=120)  # smaller
    arr = np.array(img).astype(np.float32)
    arr += rng.normal(0, 3, arr.shape)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(arr, "L").save(path)


def inspect_image(image_path: str, spec: dict, overlay_path: str) -> dict:
    img = Image.open(image_path).convert("L")
    arr = np.array(img).astype(np.float32)
    # product mask: darker than background
    mask = arr < 200
    area_ratio = float(mask.mean())
    # defect-like dark pixels inside product
    dark = (arr < 90) & mask
    dark_ratio = float(dark.mean())
    # edge density
    edges = img.filter(ImageFilter.FIND_EDGES)
    ea = np.array(edges).astype(np.float32)
    edge_mean = float(ea.mean())
    # brightness std
    std = float(arr[mask].std()) if mask.any() else float(arr.std())

    reasons = []
    score = 100.0
    if area_ratio < spec.get("min_area_ratio", 0.18):
        reasons.append(f"충진/치수 부족(면적비 {area_ratio:.3f} < {spec.get('min_area_ratio',0.18)})")
        score -= 45
    if dark_ratio > spec.get("max_dark_ratio", 0.01):
        reasons.append(f"이물/스크래치 의심(저명도비 {dark_ratio:.4f} > {spec.get('max_dark_ratio',0.01)})")
        score -= 35
    if std > spec.get("max_std", 35):
        reasons.append(f"표면 불균일(표준편차 {std:.1f} > {spec.get('max_std',35)})")
        score -= 15
    if edge_mean > spec.get("max_edge_mean", 18):
        reasons.append(f"비정상 에지 밀도({edge_mean:.1f} > {spec.get('max_edge_mean',18)})")
        score -= 10

    score = max(0, round(score, 1))
    if score >= 85 and not reasons:
        judgement = "합격"
    elif score >= 60:
        judgement = "재검"
    else:
        judgement = "불합격"

    overlay = Image.open(image_path).convert("RGB")
    ov = np.array(overlay)
    ov[dark] = [255, 40, 40]
    # border
    Image.fromarray(ov).save(overlay_path)
    ov_img = Image.open(overlay_path).convert("RGB")
    d = ImageDraw.Draw(ov_img)
    color = {"합격": (0, 140, 0), "재검": (200, 140, 0), "불합격": (200, 0, 0)}[judgement]
    d.rectangle([5, 5, 235, 25], fill=(255, 255, 255))
    d.text((8, 8), f"{judgement} ({score})", fill=color)
    ov_img.save(overlay_path)

    return {
        "file": Path(image_path).name,
        "item": spec.get("item", ""),
        "expected": spec.get("expected", ""),
        "judgement": judgement,
        "score": score,
        "area_ratio": round(area_ratio, 4),
        "dark_ratio": round(dark_ratio, 5),
        "edge_mean": round(edge_mean, 2),
        "std": round(std, 2),
        "reasons": reasons or ["기준 충족"],
        "overlay": Path(overlay_path).name,
    }


def run(input_path: str, out_dir: str) -> dict:
    inp = json.loads(Path(input_path).read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    base = Path(input_path).parent
    results = []
    for item in inp["items"]:
        img_path = base / item["file"]
        if not img_path.exists() and item.get("generate_sample"):
            _make_sample(str(img_path), item.get("sample_kind", "normal"))
        res = inspect_image(str(img_path), item, str(out / ("overlay_" + Path(item["file"]).name)))
        results.append(res)
    counts = {k: sum(1 for r in results if r["judgement"] == k) for k in ["합격", "재검", "불합격"]}
    result = {
        "line": inp.get("line", ""),
        "count": len(results),
        "counts": counts,
        "results": results,
        "summary_ko": f"{len(results)}개 반제품 검사: 합격 {counts['합격']}건, 재검 {counts['재검']}건, 불합격 {counts['불합격']}건.",
    }
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{r['item']}</td><td>{r['file']}</td><td>{r['judgement']}</td><td>{r['score']}</td><td>{r['area_ratio']}</td><td>{r['dark_ratio']}</td><td>{'; '.join(r['reasons'])}</td></tr>"
        for r in results
    )
    imgs = "".join(f"<div style='display:inline-block;margin:8px'><div>{r['item']} ({r['judgement']})</div><img src='{r['overlay']}' style='width:260px;border:1px solid #ccc'></div>" for r in results)
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-015 비전검사</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:7px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-015 · 반제품 공정 합부 판정</h1><p>{result['line']}</p><p>{result['summary_ko']}</p>
<table><thead><tr><th>품목</th><th>이미지</th><th>판정</th><th>점수</th><th>면적비</th><th>저명도비</th><th>사유</th></tr></thead><tbody>{rows}</tbody></table>
<h2>오버레이</h2>{imgs}</body></html>""", encoding="utf-8")
    md = ["# AX-015 반제품 비전검사 리포트", "", f"- 라인: {result['line']}", f"- 요약: {result['summary_ko']}", "", "| 품목 | 판정 | 점수 | 사유 |", "|---|---|---:|---|"]
    for r in results:
        md.append(f"| {r['item']} | {r['judgement']} | {r['score']} | {'; '.join(r['reasons'])} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
