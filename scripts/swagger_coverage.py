"""Swagger coverage report: which operations and documented status codes the tests have hit.

Usage: python scripts/swagger_coverage.py [--spec URL_OR_FILE] [--raw DIR] [--out DIR] [--min PERCENT]

Inputs:  OpenAPI spec of the service + calls-*.json written by the test run (one per xdist worker).
Outputs: index.html (table), summary.md (for the GitHub job summary), badge.json (shields.io endpoint).
"""

import argparse
import html
import json
import sys
from collections import defaultdict
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from petstore_qa.config import settings  # noqa: E402

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}


def load_spec(source: str) -> dict:
    if source.startswith("http"):
        return httpx.get(source, timeout=30).raise_for_status().json()
    return json.loads(Path(source).read_text())


def load_calls(raw_dir: Path) -> dict[tuple[str, str], dict[int, int]]:
    calls: dict[tuple[str, str], dict[int, int]] = defaultdict(lambda: defaultdict(int))
    for file in sorted(raw_dir.glob("calls-*.json")):
        for row in json.loads(file.read_text()):
            calls[(row["method"], row["path"])][row["status"]] += row["count"]
    return calls


def build(spec: dict, calls: dict) -> list[dict]:
    rows = []
    for path, item in spec["paths"].items():
        for method, op in item.items():
            if method not in HTTP_METHODS:
                continue
            documented = sorted(int(code) for code in op.get("responses", {}) if code.isdigit())
            hit = calls.get((method.upper(), path), {})
            rows.append(
                {
                    "method": method.upper(),
                    "path": path,
                    "summary": op.get("summary", ""),
                    "tag": (op.get("tags") or ["other"])[0],
                    "documented": documented,
                    "covered": sorted(c for c in documented if c in hit),
                    "undocumented": sorted(c for c in hit if c not in documented),
                    "calls": sum(hit.values()),
                }
            )
    return rows


def percent(part: int, total: int) -> float:
    return round(100 * part / total, 1) if total else 0.0


def badge_color(value: float) -> str:
    return "brightgreen" if value >= 90 else "green" if value >= 75 else "yellow" if value >= 50 else "red"


def render(rows: list[dict], out: Path) -> tuple[float, float]:
    out.mkdir(parents=True, exist_ok=True)
    ops_total = len(rows)
    ops_covered = sum(1 for r in rows if r["calls"])
    codes_total = sum(len(r["documented"]) for r in rows)
    codes_covered = sum(len(r["covered"]) for r in rows)
    op_pct, code_pct = percent(ops_covered, ops_total), percent(codes_covered, codes_total)

    badge = {"schemaVersion": 1, "label": "swagger coverage", "message": f"{op_pct:g}%"}
    badge["color"] = badge_color(op_pct)
    (out / "badge.json").write_text(json.dumps(badge))

    report = {
        "service": settings.service_key,
        "spec": settings.openapi_url,
        "operations": {"covered": ops_covered, "total": ops_total, "percent": op_pct},
        "status_codes": {"covered": codes_covered, "total": codes_total, "percent": code_pct},
        "endpoints": rows,
    }
    (out / "coverage-report.json").write_text(json.dumps(report, indent=2))

    md = [
        "## Swagger coverage",
        f"**Operations:** {ops_covered}/{ops_total} ({op_pct:g}%) · "
        f"**Documented status codes:** {codes_covered}/{codes_total} ({code_pct:g}%)",
        "",
        "| Method | Path | Covered codes | Missing codes | Calls |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        missing = sorted(set(r["documented"]) - set(r["covered"]))
        md.append(
            f"| {r['method']} | `{r['path']}` | {', '.join(map(str, r['covered'])) or '—'} | "
            f"{', '.join(map(str, missing)) or '—'} | {r['calls']} |"
        )
    undocumented = [r for r in rows if r["undocumented"]]
    if undocumented:
        md += ["", "**Status codes returned by the service but missing from the spec:**"]
        md += [f"- {r['method']} `{r['path']}`: {', '.join(map(str, r['undocumented']))}" for r in undocumented]
    (out / "summary.md").write_text("\n".join(md) + "\n")

    def cell(codes: list[int], cls: str) -> str:
        return " ".join(f'<span class="{cls}">{c}</span>' for c in codes) or "—"

    body = "\n".join(
        f"<tr class='{'hit' if r['calls'] else 'miss'}'><td class='m {r['method'].lower()}'>{r['method']}</td>"
        f"<td><code>{html.escape(r['path'])}</code><br><small>{html.escape(r['summary'])}</small></td>"
        f"<td>{cell(r['covered'], 'ok')}</td>"
        f"<td>{cell(sorted(set(r['documented']) - set(r['covered'])), 'no')}</td>"
        f"<td>{cell(r['undocumented'], 'warn')}</td><td>{r['calls']}</td></tr>"
        for r in rows
    )
    (out / "index.html").write_text(
        f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Swagger coverage</title>
<style>
body{{font:14px/1.5 system-ui,sans-serif;margin:32px auto;max-width:1100px;padding:0 16px;color:#1f2328}}
h1{{margin-bottom:4px}} .kpi{{display:flex;gap:16px;margin:16px 0 24px}}
.kpi div{{border:1px solid #d0d7de;border-radius:8px;padding:12px 16px}} .kpi b{{font-size:24px;display:block}}
table{{border-collapse:collapse;width:100%}} th,td{{border-bottom:1px solid #d0d7de;padding:8px;text-align:left}}
tr.miss{{background:#fff5f5}} .m{{font-weight:700;width:70px}} .get{{color:#0969da}} .post{{color:#1a7f37}}
.put{{color:#9a6700}} .delete{{color:#cf222e}} span{{border-radius:4px;padding:1px 6px;margin-right:4px}}
.ok{{background:#dafbe1}} .no{{background:#ffebe9}} .warn{{background:#fff8c5}} small{{color:#59636e}}
</style></head><body>
<h1>Swagger coverage</h1><div>Spec: <a href="{html.escape(settings.openapi_url)}">{html.escape(settings.openapi_url)}</a></div>
<div class="kpi"><div><b>{op_pct:g}%</b>operations ({ops_covered}/{ops_total})</div>
<div><b>{code_pct:g}%</b>documented status codes ({codes_covered}/{codes_total})</div></div>
<table><tr><th>Method</th><th>Path</th><th>Covered</th><th>Not covered</th><th>Not in spec</th><th>Calls</th></tr>
{body}</table></body></html>"""
    )
    return op_pct, code_pct


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", default=settings.openapi_url)
    parser.add_argument("--raw", default=settings.coverage_dir)
    parser.add_argument("--out", default="swagger-coverage/report")
    parser.add_argument("--min", type=float, default=0, help="fail if operation coverage is below this")
    args = parser.parse_args()

    rows = build(load_spec(args.spec), load_calls(Path(args.raw)))
    op_pct, code_pct = render(rows, Path(args.out))
    print(f"Swagger coverage: operations {op_pct:g}%, documented status codes {code_pct:g}%")
    if op_pct < args.min:
        print(f"Operation coverage {op_pct:g}% is below the required {args.min:g}%")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
