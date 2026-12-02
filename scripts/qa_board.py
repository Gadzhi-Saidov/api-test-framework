"""QA Board: a static dashboard rebuilt by CI after every run, no server and no manual steps.

Inputs:
  qa-board.json                         catalog of services (key must match SERVICE_KEY of the tracker)
  swagger-coverage/.../coverage-report.json   one per service, from scripts/swagger_coverage.py
  allure-report/widgets/summary.json    test results of the run
  previous board/history.json           downloaded from GitHub Pages (gh-pages branch)
Outputs (in --out): index.html, data.json, history.json

Run metadata (commit, CI link) comes from the standard GitHub Actions variables.
"""

import argparse
import json
import os
import shutil
from datetime import UTC, datetime
from pathlib import Path

HISTORY_LIMIT = 60
TEMPLATE = Path(__file__).with_name("qa_board_template.html")


def read_json(path: str | None, default):
    if path and Path(path).is_file():
        return json.loads(Path(path).read_text())
    return default


def run_meta() -> dict:
    server = os.getenv("GITHUB_SERVER_URL", "https://github.com")
    repo, run_id = os.getenv("GITHUB_REPOSITORY"), os.getenv("GITHUB_RUN_ID")
    return {
        "number": int(os.getenv("GITHUB_RUN_NUMBER", "0")),
        "date": datetime.now(UTC).isoformat(timespec="seconds"),
        "commit": (os.getenv("GITHUB_SHA") or "local")[:7],
        "branch": os.getenv("GITHUB_REF_NAME", "local"),
        "trigger": os.getenv("GITHUB_EVENT_NAME", "manual"),
        "url": f"{server}/{repo}/actions/runs/{run_id}" if repo and run_id else None,
    }


def test_stats(allure_summary: dict) -> dict:
    stat = allure_summary.get("statistic", {})
    keys = ("passed", "failed", "broken", "skipped", "unknown", "total")
    stats = {k: int(stat.get(k, 0)) for k in keys}
    stats["duration_ms"] = int(allure_summary.get("time", {}).get("duration", 0))
    executed = stats["total"] - stats["skipped"]
    stats["pass_rate"] = round(100 * stats["passed"] / executed, 1) if executed else 0.0
    return stats


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="qa-board.json")
    parser.add_argument("--coverage", action="append", default=[], help="coverage-report.json (repeatable)")
    parser.add_argument("--allure-summary")
    parser.add_argument("--history", help="history.json of the previous runs")
    parser.add_argument("--out", default="board")
    args = parser.parse_args()

    config = read_json(args.config, {})
    reports = {r["service"]: r for r in (read_json(p, None) for p in args.coverage) if r}
    tests = test_stats(read_json(args.allure_summary, {}))
    run = run_meta()

    services = []
    for svc in config.get("services", []):
        report = reports.get(svc["key"])
        services.append({**svc, "coverage": report, "connected": report is not None})

    entry = {
        **run,
        "tests": tests,
        "coverage": {
            key: {"operations": r["operations"]["percent"], "status_codes": r["status_codes"]["percent"]}
            for key, r in reports.items()
        },
    }
    history = [h for h in read_json(args.history, []) if h.get("number") != run["number"]]
    history = (history + [entry])[-HISTORY_LIMIT:]

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    data = {"config": config, "run": run, "tests": tests, "services": services}
    (out / "data.json").write_text(json.dumps(data, indent=2))
    (out / "history.json").write_text(json.dumps(history, indent=2))
    shutil.copy(TEMPLATE, out / "index.html")
    print(f"QA Board: {len(services)} service(s), {len(history)} run(s) in history -> {out}/index.html")


if __name__ == "__main__":
    main()
