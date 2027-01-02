from __future__ import annotations
import json, math, re
from pathlib import Path


def tokenize(text: str):
    return re.findall(r"[가-힣a-z0-9]{2,}", text.lower())


def tfidf_vectors(docs):
    df = {}
    toks = [tokenize(d) for d in docs]
    for t in set(w for ts in toks for w in ts):
        df[t] = sum(1 for ts in toks if t in ts)
    n = len(docs)
    vecs = []
    for ts in toks:
        tf = {}
        for w in ts:
            tf[w] = tf.get(w, 0) + 1
        v = {}
        for w, c in tf.items():
            v[w] = (1 + math.log(c)) * math.log((n + 1) / (df[w] + 1)) + 1
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({w: x / norm for w, x in v.items()})
    return vecs


def cosine(a, b):
    common = set(a) & set(b)
    return sum(a[k] * b[k] for k in common)


def run(input_path: str, out_dir: str) -> dict:
    data = json.loads(Path(input_path).read_text(encoding="utf-8-sig"))
    cases = data.get("cases", [])
    corpus = [c["title"] + " " + c.get("summary", "") + " " + " ".join(c.get("tags", [])) for c in cases]
    vecs = tfidf_vectors(corpus)

    assessments = []
    for task in data.get("tasks", []):
        q = task["description"] + " " + " ".join(task.get("keywords", []))
        qv = tfidf_vectors([q] + corpus)[0]
        scored = []
        for c, v in zip(cases, vecs):
            sim = cosine(qv, v)
            scored.append((sim, c))
        scored.sort(key=lambda x: (-x[0], x[1]["id"]))
        top = scored[:task.get("top_k", 3)]
        top_out = []
        for sim, c in top:
            top_out.append({
                "case_id": c["id"], "title": c["title"], "similarity": round(sim, 3),
                "severity": c.get("severity", "보통"), "hazard": c.get("hazard", ""),
                "preventive_measures": c.get("preventive_measures", []),
            })
        sev_rank = {"심각": 3, "높음": 2, "보통": 1, "낮음": 0}
        max_sim = top_out[0]["similarity"] if top_out else 0.0
        risk_score = min(100.0, round(max_sim * 60 + max((sev_rank.get(t["severity"], 1) * 10) for t in top_out), 1)) if top_out else 0.0
        if risk_score >= 60:
            level = "고위험"
        elif risk_score >= 35:
            level = "중위험"
        else:
            level = "저위험"
        measures = []
        for t in top_out:
            for m in t["preventive_measures"]:
                if m not in measures:
                    measures.append(m)
        assessments.append({
            "task_id": task.get("id"), "task": task["description"],
            "risk_level": level, "risk_score": risk_score,
            "matched_cases": top_out,
            "recommended_measures": measures[:6],
        })

    assessments.sort(key=lambda a: -a["risk_score"])
    result = {
        "site": data.get("site", ""), "case_count": len(cases), "task_count": len(assessments),
        "assessments": assessments,
        "summary_ko": f"{data.get('site','')} 사례검색 위험성평가: 사례 {len(cases)}건, 작업 {len(assessments)}건. 최고위험: {assessments[0]['task']}({assessments[0]['risk_level']}, {assessments[0]['risk_score']}점, 유사사례 {assessments[0]['matched_cases'][0]['case_id']}).",
    }
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    rows = "".join(
        f"<tr><td>{a['task_id']}</td><td>{a['task']}</td><td>{a['risk_score']}</td><td>{a['risk_level']}</td><td>{'; '.join(c['case_id']+'('+str(c['similarity'])+')' for c in a['matched_cases'])}</td><td>{'; '.join(a['recommended_measures'][:3])}</td></tr>"
        for a in assessments
    )
    (out / "report.html").write_text(f"""<!doctype html><html lang=ko><head><meta charset=utf-8><title>AX-033 사례검색 위험성평가</title>
<style>body{{font-family:'Malgun Gothic',sans-serif;margin:24px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #d9e2ec;padding:6px;font-size:13px}}th{{background:#f0f4f8}}</style></head>
<body><h1>AX-033 · 사례검색 기반 산업안전 위험성평가</h1><p>{result['summary_ko']}</p>
<table><thead><tr><th>ID</th><th>작업</th><th>점수</th><th>등급</th><th>유사사례(유사도)</th><th>권고 대책</th></tr></thead><tbody>{rows}</tbody></table></body></html>""", encoding="utf-8")
    md = [f"# AX-033 사례검색 기반 위험성평가 리포트", "", f"- 요약: {result['summary_ko']}", "", "| ID | 작업 | 점수 | 등급 | 유사사례 |", "|---|---|---:|---|---|"]
    for a in assessments:
        md.append(f"| {a['task_id']} | {a['task']} | {a['risk_score']} | {a['risk_level']} | {', '.join(c['case_id']+'('+str(c['similarity'])+')' for c in a['matched_cases'])} |")
        md.append(f"  - 권고: {'; '.join(a['recommended_measures'][:4])}")
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return result
