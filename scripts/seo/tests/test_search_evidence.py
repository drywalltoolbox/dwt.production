import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from summarize_search_evidence import read_inspections, summarize


class SearchEvidenceTests(unittest.TestCase):
    def test_comparison_excludes_failed_inspections(self):
        baseline = {"a": {"coverageState": "Discovered"}, "b": {"coverageState": "Unknown"}}
        current = {"a": {"http_status": 200, "coverageState": "Indexed", "googleCanonical": "c"},
                   "b": {"http_status": 403}}
        result = summarize(baseline, current)
        self.assertEqual(result["shared_successful_urls"], 1)
        self.assertEqual(result["baseline_not_yet_successfully_inspected"], 1)
        self.assertEqual(result["google_canonical_mismatches"], ["a"])
        self.assertEqual(result["inspection_errors"], ["b"])

    def test_duplicate_urls_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.jsonl"
            path.write_text((json.dumps({"url": "a"}) + "\n") * 2, encoding="utf-8")
            with self.assertRaises(ValueError):
                read_inspections([path])


if __name__ == "__main__":
    unittest.main()
