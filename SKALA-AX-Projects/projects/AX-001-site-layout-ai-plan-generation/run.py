"""AX-001 배치안 생성 CLI 진입점."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.generator import generate_candidates
from src.model import ProjectInput
from src.report import render_html, render_markdown, results_to_json

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))


def main() -> int:
    parser = argparse.ArgumentParser(description="AX-001 단지 배치계획 AI 배치안 생성")
    parser.add_argument("--input", default=str(BASE_DIR / "data" / "sample_site.json"),
                        help="입력 JSON 경로")
    parser.add_argument("--out", default=str(BASE_DIR / "output"),
                        help="결과 출력 디렉토리")
    parser.add_argument("--candidates", type=int, default=3, help="생성할 후보 수")
    parser.add_argument("--seed", type=int, default=42, help="난수 시드")
    args = parser.parse_args()

    try:
        project = ProjectInput.from_json(args.input)
    except (OSError, KeyError, ValueError, TypeError) as exc:
        print(f"입력 오류: {exc}", file=sys.stderr)
        return 1

    candidates = generate_candidates(
        project, n_candidates=args.candidates, seed=args.seed
    )
    candidates.sort(key=lambda c: c.metrics.score, reverse=True)
    for idx, c in enumerate(candidates, start=1):
        c.id = f"AN-{idx:02d}"
        c.title_ko = f"안 {idx:02d} · {c.title_ko.split(' · ', 1)[-1]}"

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / "report.html"
    md_path = out_dir / "report.md"
    json_path = out_dir / "results.json"
    render_html(candidates, project, str(html_path))
    render_markdown(candidates, project, str(md_path))
    results_to_json(candidates, project, str(json_path))

    print(f"단지: {project.site.name} | 후보 {len(candidates)}개 생성")
    for c in candidates:
        m = c.metrics
        print(
            f"  {c.id} {c.title_ko} | 점수 {m.score:.0f}/100 | "
            f"건폐율 {m.coverage * 100:.1f}% | 용적률 {m.far:.2f} | "
            f"주차 {m.parking_provided}/{m.parking_required} | "
            f"최소간격 {m.actual_min_gap:.1f}m | "
            f"{'제약충족' if m.constraints_satisfied else '제약미충족'}"
        )
    print(f"최우선: {candidates[0].id} ({candidates[0].title_ko})")
    print(f"산출물: {html_path}, {md_path}, {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
