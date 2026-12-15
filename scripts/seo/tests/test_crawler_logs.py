import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CrawlerLogTests(unittest.TestCase):
    def test_range_verification_and_php_correlation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "ranges.json").write_text(json.dumps({
                "prefixes": [{"ipv4Prefix": "192.0.2.0/24"}],
            }), encoding="utf-8")
            (root / "inspection.json").write_text(json.dumps({
                "results": [{"url": "https://drywalltoolbox.com/products/test", "coverageState": "Discovered"}],
            }), encoding="utf-8")
            (root / "access.log").write_text(
                '192.0.2.1 - - [12/Dec/2026:16:00:00 +0000] "GET /products/test HTTP/1.1" 500 10 "-" "Googlebot/2.1"\n'
                '198.51.100.1 - - [12/Dec/2026:16:00:00 +0000] "GET /products/test HTTP/1.1" 200 10 "-" "Googlebot/2.1"\n',
                encoding="utf-8",
            )
            (root / "php.log").write_text(
                '[12-Dec-2026 16:00:00 UTC] PHP Parse error: in /wp-content/mu-plugins/dtb-marketing/bootstrap.php on line 18\n',
                encoding="utf-8",
            )
            script = Path(__file__).resolve().parents[1] / "gsc_crawler_logs.py"
            subprocess.run([
                sys.executable, str(script), "--ranges", str(root / "ranges.json"),
                "--inspection", str(root / "inspection.json"), "--logs", str(root / "access.log"),
                "--php-errors", str(root / "php.log"), "--out", str(root / "out.json"),
            ], check=True)
            result = json.loads((root / "out.json").read_text(encoding="utf-8"))
            self.assertEqual(result["counts"]["range_verified_googlebot_ua"], 1)
            self.assertEqual(result["counts"]["unverified_googlebot_ua"], 1)
            self.assertEqual(result["inspection_urls_seen"], 1)
            self.assertEqual(result["server_error_same_second_php_signatures"][0]["signatures"][0]["source"],
                             "dtb-marketing/bootstrap.php")
            self.assertNotIn("192.0.2.1", json.dumps(result))


if __name__ == "__main__":
    unittest.main()
