"""Cost-bounded local pipeline for digital asset experiments."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
ALLOWED_LICENSES = {"CC0-1.0", "CC-BY-4.0", "CC-BY-SA-4.0", "ODC-BY-1.0", "PDDL-1.0"}
MAX_SIGNALS = 500
MAX_SOURCES = 100
MAX_EVIDENCE_BYTES = 10_000_000


def read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def score_signals(signals: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if len(signals) > MAX_SIGNALS:
        raise ValueError(f"signal limit exceeded ({MAX_SIGNALS})")
    groups: dict[str, dict[str, Any]] = {}
    for row in signals:
        query = str(row.get("query", "")).strip().lower()
        if not query:
            continue
        group = groups.setdefault(query, {"query": query, "mentions": 0, "sources": set(), "synthetic_only": True})
        count = max(0, min(int(row.get("count", 1)), 1000))
        group["mentions"] += count
        group["sources"].add(str(row.get("source", "unknown")))
        group["synthetic_only"] &= bool(row.get("is_synthetic", False))
    scored = []
    for g in groups.values():
        diversity = len(g["sources"])
        score = min(100, round(10 * (g["mentions"] ** 0.5) + 12 * diversity))
        scored.append({"query": g["query"], "score": score, "mentions": g["mentions"],
                       "source_count": diversity, "evidence_quality": "synthetic_demo" if g["synthetic_only"] else "unverified_local_signal"})
    return sorted(scored, key=lambda x: (-x["score"], x["query"]))


def validate_sources(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if len(sources) > MAX_SOURCES:
        raise ValueError(f"source limit exceeded ({MAX_SOURCES})")
    results = []
    for source in sources:
        license_id = str(source.get("license", ""))
        evidence_url = str(source.get("license_evidence_url", ""))
        checked_at = str(source.get("license_checked_at", ""))
        valid = (license_id in ALLOWED_LICENSES and evidence_url.startswith("https://")
                 and len(evidence_url) <= 2048 and bool(checked_at))
        results.append({"source_id": source.get("source_id", "unknown"), "license": license_id,
                        "status": "candidate_evidence_present_unverified" if valid else "rejected_missing_or_unapproved_license_evidence",
                        "license_evidence_url": evidence_url if valid else None,
                        "license_checked_at": checked_at if valid else None,
                        "downloaded": False, "republished": False, "commercial_use_allowed": False})
    return results


def generate_synthetic_csv(path: Path, rows: int = 250, seed: int = 20261202) -> None:
    if not 1 <= rows <= 5000:
        raise ValueError("rows must be between 1 and 5000")
    rng = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["record_id", "department", "category", "estimated_amount_uyu", "bid_count",
              "award_ratio", "delivery_delay_days", "is_synthetic"]
    departments = ["Montevideo", "Canelones", "Maldonado", "Salto", "Colonia"]
    categories = ["software", "limpieza", "mantenimiento", "alimentos", "transporte"]
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for i in range(rows):
            estimate = round(rng.uniform(20_000, 8_000_000), 2)
            writer.writerow({"record_id": f"SYN-{i+1:05}", "department": rng.choice(departments),
                             "category": rng.choice(categories), "estimated_amount_uyu": f"{estimate:.2f}",
                             "bid_count": rng.randint(1, 12), "award_ratio": f"{rng.uniform(0.65, 1.25):.4f}",
                             "delivery_delay_days": rng.randint(-20, 180), "is_synthetic": "true"})


def validate_csv(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("dataset is empty")
    if any(r.get("is_synthetic") != "true" for r in rows):
        raise ValueError("dataset contains a row not marked synthetic")
    if len({r["record_id"] for r in rows}) != len(rows):
        raise ValueError("duplicate record_id")
    return {"rows": len(rows), "columns": list(rows[0]), "all_rows_marked_synthetic": True}


def verified_revenue(evidence: list[dict[str, Any]]) -> dict[str, Any]:
    total = 0.0
    accepted = 0
    rejected = 0
    for item in evidence:
        amount = float(item.get("amount", 0))
        proof = str(item.get("evidence_reference", ""))
        if amount > 0 and proof.startswith("local:") and len(proof) <= 512:
            total += amount
            accepted += 1
        else:
            rejected += 1
    return {"verified_revenue": round(total, 2), "currency": "UYU", "accepted_payments": accepted,
            "rejected_unverified_entries": rejected, "profit_after_costs": None,
            "note": "Costs and net profit are not estimated; only evidenced receipts are counted."}


def run(config: Path = ROOT / "config", out: Path = ROOT / "outputs", reports: Path = ROOT / "reports") -> dict[str, Any]:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    signals = read_json(config / "signals.json", [])
    sources = read_json(config / "sources.json", [])
    revenue = read_json(config / "revenue_evidence.json", [])
    opportunities = score_signals(signals)
    source_status = validate_sources(sources)
    dataset = out / f"synthetic_public_procurement_uy_{stamp}.csv"
    generate_synthetic_csv(dataset)
    validation = validate_csv(dataset)
    report = {"run_id": stamp, "mode": "non_commercial", "external_network_requests": 0,
              "opportunities": opportunities, "source_checks": source_status, "dataset": {
                  "path": dataset.name, **validation, "sha256": digest(dataset)},
              "revenue": verified_revenue(revenue), "cost_limit_usd": 0, "actual_cost_usd": 0,
              "commercial_publication": False}
    report_path = reports / f"run_{stamp}.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report["report_path"] = str(report_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("run")
    p.add_argument("--config", type=Path, default=ROOT / "config")
    p.add_argument("--out", type=Path, default=ROOT / "outputs")
    p.add_argument("--reports", type=Path, default=ROOT / "reports")
    args = parser.parse_args()
    if args.command == "run":
        print(json.dumps(run(args.config, args.out, args.reports), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
