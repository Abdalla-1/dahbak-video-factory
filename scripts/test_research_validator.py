import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "validate_research.py"


class ResearchValidatorTests(unittest.TestCase):
    def run_validator(self, records):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "records.json"
            path.write_text(json.dumps(records), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(VALIDATOR), str(path)],
                capture_output=True, text=True, check=False,
            )

    def test_valid_egypt_gold_price(self):
        result = self.run_validator([{
            "title": "Sample source record",
            "url": "https://example.org/gold",
            "publisher": "Example publisher",
            "published_at": "2026-12-13T08:00:00+02:00",
            "collected_at": "2026-12-13T09:00:00+02:00",
            "observed_at": "2026-12-13T08:55:00+02:00",
            "kind": "gold_price",
            "confidence": "high",
            "methodology": "Illustrative test methodology",
            "value": 5000,
            "currency": "EGP",
            "unit": "gram",
            "karat": 21,
            "market": "Egypt",
            "price_type": "indicative",
        }])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_rejects_missing_price_timestamp_and_timezone(self):
        result = self.run_validator([{
            "title": "Incomplete price",
            "url": "https://example.org/gold",
            "publisher": "Example",
            "published_at": "2026-12-13T08:00:00",
            "collected_at": "2026-12-13T09:00:00+02:00",
            "kind": "gold_price",
            "confidence": "high",
            "value": 5000,
            "currency": "EGP",
            "unit": "gram",
            "karat": 21,
            "market": "Egypt",
        }])
        self.assertEqual(result.returncode, 1)
        self.assertIn("timezone", result.stdout)
        self.assertIn("observed_at", result.stdout)
        self.assertIn("methodology", result.stdout)


if __name__ == "__main__":
    unittest.main()
