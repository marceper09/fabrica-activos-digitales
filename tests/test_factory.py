import csv
import json
import tempfile
import unittest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import factory


class FactoryTests(unittest.TestCase):
    def test_signal_demo_stays_marked_as_synthetic(self):
        result = factory.score_signals([{"query": "idea", "count": 9, "source": "demo", "is_synthetic": True}])
        self.assertEqual(result[0]["evidence_quality"], "synthetic_demo")

    def test_unapproved_or_missing_license_is_rejected(self):
        result = factory.validate_sources([{"source_id": "x", "license": "MIT"}])
        self.assertTrue(result[0]["status"].startswith("rejected"))
        self.assertFalse(result[0]["downloaded"])

    def test_evidenced_license_metadata_does_not_download(self):
        result = factory.validate_sources([{"source_id": "x", "license": "CC0-1.0",
                                            "license_evidence_url": "https://example.org/license",
                                            "license_checked_at": "2026-12-02"}])
        self.assertEqual(result[0]["status"], "candidate_evidence_present_unverified")
        self.assertFalse(result[0]["republished"])
        self.assertFalse(result[0]["commercial_use_allowed"])

    def test_dataset_is_deterministic_synthetic_and_validated(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "data.csv"
            factory.generate_synthetic_csv(p, rows=20, seed=3)
            self.assertEqual(factory.validate_csv(p)["rows"], 20)
            a = p.read_bytes()
            factory.generate_synthetic_csv(p, rows=20, seed=3)
            self.assertEqual(a, p.read_bytes())

    def test_revenue_requires_local_evidence(self):
        result = factory.verified_revenue([{"amount": 100, "evidence_reference": "guess"}])
        self.assertEqual(result["verified_revenue"], 0)
        self.assertEqual(result["rejected_unverified_entries"], 1)

    def test_run_creates_auditable_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            config = base / "config"
            config.mkdir()
            for name, data in [("signals.json", []), ("sources.json", []), ("revenue_evidence.json", [])]:
                (config / name).write_text(json.dumps(data), encoding="utf-8")
            result = factory.run(config, base / "out", base / "reports")
            self.assertEqual(result["revenue"]["verified_revenue"], 0)
            self.assertEqual(result["dataset"]["rows"], 250)
            self.assertEqual(len(result["dataset"]["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
