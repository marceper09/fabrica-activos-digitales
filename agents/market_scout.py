"""Summarize sourced, non-commercial market evidence without inferring sales."""
import json
from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import urlencode
from agents.public_reconstructor import request_limited

ROOT = Path(__file__).resolve().parents[1]
QUERIES = ["tender dataset in:title is:issue", "synthetic procurement data in:title is:issue"]


def live_public_signals(timeout=20):
    """Count public GitHub issue signals; record no usernames, bodies, or comments."""
    results = []
    for query in QUERIES:
        url = "https://api.github.com/search/issues?" + urlencode({"q": query, "per_page": 10, "sort": "updated"})
        payload = json.loads(request_limited(url, max_bytes=2_000_000, timeout=timeout))
        items = payload.get("items", [])
        relevant = []
        for item in items:
            title = str(item.get("title", ""))[:240]
            item_url = str(item.get("html_url", ""))
            if item_url.startswith("https://github.com/"):
                relevant.append({"title": title, "url": item_url,
                                 "created_at": item.get("created_at"), "comments": int(item.get("comments", 0))})
        results.append({"query": query, "reported_issue_count": int(payload.get("total_count", 0)),
                        "recent_titles_for_relevance_review": relevant})
    return {"source": "GitHub public issue search API", "checked_at": datetime.now(timezone.utc).isoformat(),
            "paid_intent_inferred": False, "note": "Public issue counts and titles are weak demand proxies, not buyer confirmation.",
            "queries": results}


def evaluate(path=ROOT / "market" / "market_evidence.json"):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    pain = data.get("buyer_problem_evidence", [])
    direct = [item for item in pain if item.get("purchase_intent") is True]
    competition = data.get("competition_evidence", [])
    return {
        "candidate": data["candidate"],
        "pain_signals": len(pain),
        "direct_purchase_intent_signals": len(direct),
        "competitors_or_free_substitutes": len(competition),
        "market_status": "hold_for_buyer_validation" if not direct else "proceed_to_paid_pilot_test",
        "commercial_evidence": data.get("commercial_evidence", {})
    }


if __name__ == "__main__":
    result = evaluate()
    result["live_public_signals"] = live_public_signals()
    print(json.dumps(result, ensure_ascii=False, indent=2))
