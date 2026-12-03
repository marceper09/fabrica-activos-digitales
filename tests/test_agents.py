import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agents.economic_gate import evaluate as evaluate_economics
from agents.market_scout import evaluate as evaluate_market, live_public_signals
from agents.public_reconstructor import fetch_records, request_limited, verify_license, health_check


class AgentTests(unittest.TestCase):
    def test_economic_gate_rejects_unpaid_market(self):
        result = evaluate_economics()
        self.assertEqual(result["commercial_status"], "reject_or_hold_no_verified_economic_viability")
        self.assertFalse(result["commercial_publication_allowed"])

    def test_market_scout_does_not_confuse_pain_with_purchase(self):
        result = evaluate_market()
        self.assertGreater(result["pain_signals"], 0)
        self.assertEqual(result["direct_purchase_intent_signals"], 0)
        self.assertEqual(result["market_status"], "hold_for_buyer_validation")

    def test_reconstructor_rejects_external_hosts(self):
        with self.assertRaises(ValueError):
            request_limited("https://example.org/data", 20)

    def test_reconstructor_caps_rows(self):
        with self.assertRaises(ValueError):
            fetch_records(5001)

    def test_source_license_is_verified_from_original_metadata(self):
        page = b"<html><p>Dataset 0037582 license: Creative Commons Attribution 4.0</p></html>"
        with patch("agents.public_reconstructor.request_limited", return_value=page):
            result = verify_license()
        self.assertEqual(result["license"], "CC-BY-4.0")
        self.assertEqual(result["status"], "verified_at_source")

    def test_market_scout_live_signal_is_not_purchase_intent(self):
        payload = json.dumps({"total_count": 1, "items": [{"title": "Need a tender data export", "html_url":
                             "https://github.com/example/project/issues/1", "created_at": "2026-01-01T00:00:00Z",
                             "comments": 2, "user": {"login": "not-recorded"}}]}).encode()
        with patch("agents.market_scout.request_limited", return_value=payload):
            result = live_public_signals()
        self.assertFalse(result["paid_intent_inferred"])
        self.assertNotIn("user", json.dumps(result))

    def test_source_health_check_requires_original_license_and_live_api(self):
        license_html = b"<html>0037582 Creative Commons Attribution 4.0</html>"
        api_json = json.dumps({"count": 4799, "data": [{"award_date": "30-Jun-2026"}]}).encode()
        with patch("agents.public_reconstructor.request_limited", side_effect=[license_html, api_json]):
            result = health_check()
        self.assertEqual(result["status"], "healthy")
        self.assertEqual(result["available_rows"], 4799)
        self.assertFalse(result["full_dataset_downloaded"])


if __name__ == "__main__":
    unittest.main()
