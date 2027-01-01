"""AX-003 실행 진입점."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.engine import analyze
from src.model import ProjectInput
from src.report import render_html, render_markdown, results_to_json


def main() -> int:
    parser = argparse.ArgumentParser(description="AX-003 대지·법규 분석")
    parser.add_argument("--input", default=str(BASE_DIR / "data" / "sample_input.json"))
    parser.add_argument("--out", default=str(BASE_DIR / "output"))
    args = parser.parse_args()

    project = ProjectInput.from_json(args.input)
    result = analyze(project)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    render_html(project, result, str(out / "report.html"))
    render_markdown(project, result, str(out / "report.md"))
    results_to_json(project, result, str(out / "results.json"))

    print(f"대지: {project.site.name} | 적합도 {result.score:.1f}/100")
    for c in result.checks:
        print(f"  [{c.status}] {c.message}")
    print(f"최상위 유사 사례: {result.case_matches[0]['name'] if result.case_matches else '없음'}")
    print(f"산출물: {out / 'report.html'}, {out / 'report.md'}, {out / 'results.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
