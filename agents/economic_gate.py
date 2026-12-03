"""Fail-closed economic gate: no commercial pass without verified paid demand."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def evaluate(evidence_path=ROOT / "market" / "market_evidence.json"):
    evidence = json.loads(Path(evidence_path).read_text(encoding="utf-8"))
    commercial = evidence["commercial_evidence"]
    paid = int(commercial.get("paid_pilots", 0)) + int(commercial.get("verified_sales", 0))
    verified = float(commercial.get("revenue_uyu", 0))
    viable = paid >= 1 and verified > 0 and bool(commercial.get("unit_economics_positive", False))
    result = {
        "commercial_status": "eligible_for_review" if viable else "reject_or_hold_no_verified_economic_viability",
        "paid_demand_events": paid,
        "verified_revenue_uyu": verified,
        "unit_economics_positive": bool(commercial.get("unit_economics_positive", False)),
        "commercial_publication_allowed": False,
        "reason": "A paid event and positive net unit economics are required; commercial permission and labor-regime review remain separate gates."
    }
    return result


if __name__ == "__main__":
    print(json.dumps(evaluate(), ensure_ascii=False, indent=2))
