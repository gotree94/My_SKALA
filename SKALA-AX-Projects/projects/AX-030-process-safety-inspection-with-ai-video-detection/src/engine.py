from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _font(size=14):
    for name in ["malgun.ttf", "arial.ttf", "DejaVuSans.ttf"]:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()


# Distinct palette: green vest (person), blue workwear (person), yellow helmet,
# orange/red fire (equipment zone only), gray smoke (equipment zone only)
VEST = (30, 200, 90)
WORKWEAR = (40, 90, 210)
HELMET = (240, 220, 40)
DEFAULT_ZONE = {"x1": 420, "y1": 120, "x2": 620, "y2": 420}


def make_frame(spec: dict, size=(640, 480)) -> Image.Image:
    w, h = size
    img = Image.new("RGB", (w, h), (70, 80, 90))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 320, w, h], fill=(95, 95, 100))  # floor
    d.rectangle([20, 180, 100, 320], fill=(60, 110, 140))
    d.rectangle([520, 160, 620, 320], fill=(60, 110, 140))
    d.text((28, 185), "P-1", fill=(220, 220, 220), font=_font(12))
    d.text((528, 165), "P-2", fill=(220, 220, 220), font=_font(12))
    z = spec.get("restricted_zone", DEFAULT_ZONE)
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.rectangle([z["x1"], z["y1"], z["x2"], z["y2"]], fill=(220, 40, 40, 60), outline=(220, 40, 40, 200))
    od.text((z["x1"] + 5, z["y1"] + 5), "RESTRICTED", fill=(255, 80, 80, 255), font=_font(14))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(img)

    for p in spec.get("persons", []):
        px, py = int(p["x"]), int(p["y"])
        helmet = bool(p.get("helmet", True))
        vest = bool(p.get("vest", True))
        d.rectangle([px + 5, py + 70, px + 18, py + 120], fill=(50, 50, 70))
        d.rectangle([px + 27, py + 70, px + 40, py + 120], fill=(50, 50, 70))
        body = VEST if vest else WORKWEAR
        d.rectangle([px, py + 20, px + 45, py + 75], fill=body)
        d.rectangle([px - 8, py + 25, px + 2, py + 65], fill=body)
        d.rectangle([px + 43, py + 25, px + 53, py + 65], fill=body)
        d.ellipse([px + 10, py - 5, px + 38, py + 22], fill=(210, 170, 140))
        if helmet:
            d.rectangle([px + 8, py - 12, px + 40, py + 2], fill=HELMET)
            d.rectangle([px + 5, py - 2, px + 43, py + 4], fill=HELMET)

    if spec.get("smoke"):
        for cx, cy, r in [(540, 120, 26), (555, 95, 22), (570, 75, 18), (585, 60, 15)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 150, 150))
    if spec.get("fire"):
        d.ellipse([490, 260, 535, 320], fill=(240, 70, 20))
        d.ellipse([498, 240, 530, 300], fill=(255, 120, 20))
        d.ellipse([505, 230, 525, 280], fill=(255, 200, 40))

    d.rectangle([0, 0, w, 28], fill=(30, 30, 30))
    d.text((8, 6), f"{spec.get('id','')} {spec.get('name','')}", fill=(240, 240, 240), font=_font(14))
    return img


def _is_person_color(r, g, b):
    is_vest = (g > 150 and r < 90 and b < 140)
    is_workwear = (b > 150 and r < 90 and g < 140)
    return is_vest or is_workwear


def _find_person_bboxes(img: Image.Image):
    w, h = img.size
    pxs = img.load()
    col_counts = [sum(1 for y in range(h) if _is_person_color(*pxs[x, y])) for x in range(w)]
    bboxes = []
    in_blob = False
    x0 = 0
    for x in range(w + 1):
        c = col_counts[x] if x < w else 0
        if c >= 5 and not in_blob:
            in_blob = True
            x0 = x
        elif c < 2 and in_blob:
            in_blob = False
            x1 = x
            if x1 - x0 >= 15:
                ys = [y for y in range(h) for xx in range(x0, x1) if _is_person_color(*pxs[xx, y])]
                if ys:
                    bboxes.append((x0, min(ys), x1, max(ys)))
    merged = []
    for b in bboxes:
        if not merged or b[0] - merged[-1][2] > 15:
            merged.append(b)
        else:
            m = merged[-1]
            merged[-1] = (m[0], min(m[1], b[1]), max(m[2], b[2]), max(m[3], b[3]))
    return merged


def detect_frame(img: Image.Image, restricted_zone: dict) -> dict:
    w, h = img.size
    pxs = img.load()
    bboxes = _find_person_bboxes(img)
    zx1, zy1, zx2, zy2 = restricted_zone["x1"], restricted_zone["y1"], restricted_zone["x2"], restricted_zone["y2"]

    persons = []
    helmet_violations = 0
    intrusion = False
    for (x0, y0, x1, y2) in bboxes:
        hy0, hy1 = max(0, y0 - 35), y0 + 10
        yellow = sum(
            1 for y in range(hy0, min(h, hy1))
            for x in range(max(0, x0 - 5), min(w, x1 + 5))
            if (lambda c: c[0] > 180 and c[1] > 170 and c[2] < 120)(pxs[x, y])
        )
        has_helmet = yellow >= 40
        overlap = not (x1 < zx1 or x0 > zx2 or y2 < zy1 or y0 > zy2)
        if not has_helmet:
            helmet_violations += 1
        if overlap:
            intrusion = True
        persons.append({"bbox": [x0, y0, x1, y2], "helmet": has_helmet, "intrusion": overlap})

    # Fire/smoke only in equipment zone (x > 440) to avoid person/helmet colors
    fire_px = smoke_px = 0
    for y in range(h):
        for x in range(440, w):
            r, g, b = pxs[x, y]
            if r > 200 and g < 130 and b < 80:
                fire_px += 1
            elif 120 <= r <= 185 and 120 <= g <= 185 and 120 <= b <= 185 and abs(r-g) < 12 and abs(g-b) < 12 and y < 260:
                smoke_px += 1
    fire_detected = fire_px >= 150
    smoke_detected = smoke_px >= 300

    alerts = []
    if helmet_violations > 0:
        alerts.append(f"PPE 위반: 헬멧 미착용 {helmet_violations}명")
    if intrusion:
        alerts.append("제한구역 침입 감지")
    if fire_detected:
        alerts.append("화재 징후 감지(고온/화염 색상)")
    if smoke_detected:
        alerts.append("연기 징후 감지")
    if not alerts:
        alerts.append("이상 없음")

    if fire_detected or (intrusion and helmet_violations > 0):
        risk = "긴급"
    elif intrusion or helmet_violations > 0 or smoke_detected:
        risk = "경고"
    else:
        risk = "정상"

    return {
        "person_count": len(persons),
        "helmet_violations": helmet_violations,
        "intrusion": intrusion,
        "smoke_detected": smoke_detected,
        "fire_detected": fire_detected,
        "risk_level": risk,
        "alerts": alerts,
        "persons": persons,
        "metrics": {"fire_pixels": fire_px, "smoke_pixels": smoke_px},
    }


def annotate(img: Image.Image, det: dict, restricted_zone: dict) -> Image.Image:
    out = img.copy().convert("RGBA")
    d = ImageDraw.Draw(out)
    z = restricted_zone
    d.rectangle([z["x1"], z["y1"], z["x2"], z["y2"]], outline=(255, 60, 60, 255), width=2)
    for p in det["persons"]:
        x0, y0, x1, y1 = p["bbox"]
        color = (255, 200, 0, 255) if (p["helmet"] and not p["intrusion"]) else (255, 50, 50, 255)
        d.rectangle([x0 - 5, y0 - 35, x1 + 5, y1 + 5], outline=color, width=2)
        label = ["Helmet" if p["helmet"] else "NO HELMET"]
        if p["intrusion"]:
            label.append("INTRUSION")
        d.text((x0 - 5, max(0, y0 - 48)), " / ".join(label), fill=color, font=_font(12))
    msg = " | ".join(det["alerts"])
    d.rectangle([0, out.size[1] - 28, out.size[0], out.size[1]], fill=(0, 0, 0, 160))
    d.text((8, out.size[1] - 22), f"[{det['risk_level']}] {msg}", fill=(255, 255, 255, 255), font=_font(13))
    return out.convert("RGB")


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    out = Path(out_dir); (out / "frames").mkdir(parents=True, exist_ok=True)
    frames_out = []
    for spec in data.get("frames", []):
        frame = make_frame(spec)
        frame_path = out / "frames" / f"{spec['id']}_raw.png"
        frame.save(frame_path)
        zone = spec.get("restricted_zone", DEFAULT_ZONE)
        det = detect_frame(frame, zone)
        ann = annotate(frame, det, zone)
        ann_path = out / "frames" / f"{spec['id']}_annotated.png"
        ann.save(ann_path)
        frames_out.append({"id": spec["id"], "name": spec.get("name", ""),
                           "image_raw": frame_path.name, "image_annotated": ann_path.name, **det})

    total_alerts = sum(1 for f in frames_out if f["risk_level"] != "정상")
    urgent = sum(1 for f in frames_out if f["risk_level"] == "긴급")
    result = {
        "site": data.get("site", ""), "date": data.get("date", ""),
        "frame_count": len(frames_out), "alert_frame_count": total_alerts, "urgent_count": urgent,
        "frames": frames_out,
        "summary_ko": f"{data.get('site','')} 점검: 프레임 {len(frames_out)}건 중 이상 {total_alerts}건(긴급 {urgent}건).",
    }
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{f['id']}</td><td>{f['name']}</td><td>{f['person_count']}</td><td>{f['helmet_violations']}</td><td>{'Y' if f['intrusion'] else 'N'}</td><td>{'Y' if f['smoke_detected'] else 'N'}</td><td>{'Y' if f['fire_detected'] else 'N'}</td><td>{f['risk_level']}</td><td>{'; '.join(f['alerts'])}</td></tr>"
        for f in frames_out
    )
    imgs = "".join(
        f"<div style='margin:10px 0'><h3>{f['id']} {f['name']} ({f['risk_level']})</h3><img src='frames/{f['image_annotated']}' style='max-width:640px;border:1px solid #ccc'></div>"
        for f in frames_out
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-030 공정안전 영상감지</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-030 · 공정 안전 점검 AI 영상 감지</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>ID</th><th>프레임</th><th>인원</th><th>헬멧위반</th><th>침입</th><th>연기</th><th>화재</th><th>등급</th><th>알림</th></tr></thead><tbody>{rows}</tbody></table>
<h2>주석 프레임</h2>{imgs}</body></html>""", encoding="utf-8")
    md = [f"# AX-030 공정 안전 점검 AI 영상 감지 리포트", "", f"- 현장: {result['site']}", f"- 요약: {result['summary_ko']}", "", "| ID | 프레임 | 인원 | 헬멧위반 | 침입 | 연기 | 화재 | 등급 | 알림 |", "|---|---|---:|---:|---|---|---|---|---|"]
    for f in frames_out:
        md.append(f"| {f['id']} | {f['name']} | {f['person_count']} | {f['helmet_violations']} | {'Y' if f['intrusion'] else 'N'} | {'Y' if f['smoke_detected'] else 'N'} | {'Y' if f['fire_detected'] else 'N'} | {f['risk_level']} | {'; '.join(f['alerts'])} |")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result

