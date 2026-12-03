"""Run daily non-commercial monitoring and retain a compact, auditable report."""
import json
import sys
import unittest
import os
from datetime import datetime, timezone
from pathlib import Path

from agents.economic_gate import evaluate as economic_gate
from agents.market_scout import evaluate as market_scout, live_public_signals
from agents.public_reconstructor import health_check

ROOT = Path(__file__).resolve().parents[1]


def run():
    health = unittest.TextTestRunner(verbosity=1).run(
        unittest.defaultTestLoader.discover(str(ROOT / "tests")))
    if not health.wasSuccessful():
        raise RuntimeError("tests failed; refusing to continue")
    report = {
        "run_at": datetime.now(timezone.utc).isoformat(),
        "mode": "non_commercial",
        "checks": {"tests": "passed", "original_source": health_check(),
                   "market": market_scout(), "public_signals": live_public_signals(),
                   "economic_gate": economic_gate()},
        "paid_demand_events": 0,
        "revenue_uyu": 0,
        "commercial_publication": False,
        "cost_limit_usd": 0,
        "external_sources": ["api.github.com", "datacatalog.worldbank.org", "datacatalogapi.worldbank.org"]
    }
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    name = "daily_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ".json"
    path = reports / name
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        signal_counts = [item["reported_issue_count"] for item in report["checks"]["public_signals"]["queries"]]
        summary = ("## Daily non-commercial run\n\n"
                   f"- Source health: {report['checks']['original_source']['status']} "
                   f"({report['checks']['original_source']['available_rows']} rows advertised)\n"
                   f"- Public issue search counts: {', '.join(map(str, signal_counts))}; not paid intent\n"
                   "- Paid demand events: 0\n- Verified revenue: UYU 0\n"
                   "- Commercial publication: disabled\n")
        with Path(summary_path).open("a", encoding="utf-8") as f:
            f.write(summary)
    print(json.dumps({"report": str(path), "market_status": report["checks"]["economic_gate"]["commercial_status"],
                      "paid_demand_events": 0, "revenue_uyu": 0}, ensure_ascii=False, indent=2))
    return report


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        print(json.dumps({"status": "failed_closed", "error_type": type(exc).__name__, "message": str(exc)}), file=sys.stderr)
        sys.exit(1)
