import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import check_tnc_updates as watcher


class TncWatcherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.report = self.root / "report.md"
        self.url = "https://example.org/terms"

    def write_card(self, name, baseline, *, expires=None, url=None):
        path = self.root / f"{name}.json"
        card = {"cardName": name, "sources": [{"url": url or self.url, "contentHash": baseline}]}
        if expires:
            card["rules"] = [{"categoryName": "Bonus", "validUntil": expires}]
        path.write_text(json.dumps(card), encoding="utf-8")
        return path

    def run_watcher(self, outcomes, *, update=False):
        argv = ["check_tnc_updates", "--report", str(self.report)] + (["--update-hashes"] if update else [])
        with patch.object(watcher, "CARDS_DIR", self.root), patch("sys.argv", argv), patch(
            "builtins.print"
        ), patch.object(watcher, "fetch_normalized_hash", side_effect=lambda url: outcomes[url]) as fetch:
            status = watcher.main()
        return status, self.report.read_text(encoding="utf-8"), fetch

    def test_reports_absent_baselines_without_writing_even_for_duplicate_urls(self):
        a = self.write_card("a", None)
        self.write_card("b", None)
        before = a.read_bytes()
        status, report, fetch = self.run_watcher({self.url: ("new-hash", None)})
        self.assertEqual(status, 0)
        fetch.assert_called_once_with(self.url)
        self.assertIn("2; distinct URLs fetched: 1", report)
        self.assertIn("No stored baselines", report)
        self.assertEqual(before, a.read_bytes())

    def test_changed_baseline_still_uses_exit_two_and_other_matching_rule_is_not_changed(self):
        self.write_card("changed", "old-hash")
        self.write_card("current", "new-hash")
        status, report, fetch = self.run_watcher({self.url: ("new-hash", None)})
        self.assertEqual(status, 2)
        fetch.assert_called_once_with(self.url)
        self.assertIn("changed baselines: 1", report)
        self.assertIn("**changed**", report)
        self.assertNotIn("**current**", report)

    def test_application_of_baseline_remains_explicit(self):
        a = self.write_card("a", None)
        status, _, _ = self.run_watcher({self.url: ("new-hash", None)}, update=True)
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(a.read_text())["sources"][0]["contentHash"], "new-hash")

    def test_expiries_and_failed_fetches_are_independent_of_hash_changes(self):
        now = dt.datetime.now(dt.timezone.utc).date()
        self.write_card("soon", "old-hash", expires=(now + dt.timedelta(days=3)).isoformat())
        self.write_card("later", "old-hash", expires=(now + dt.timedelta(days=31)).isoformat())
        status, report, fetch = self.run_watcher({self.url: (None, "timeout")})
        self.assertEqual(status, 0)
        fetch.assert_called_once_with(self.url)
        self.assertIn("Failed URL fetches: 1", report)
        self.assertIn("Cataloged expiries in the next 30 days", report)
        expiry_section, _ = report.split("## Unreachable Sources", 1)
        self.assertIn("**soon** (Bonus)", expiry_section)
        self.assertNotIn("**later**", expiry_section)


if __name__ == "__main__":
    unittest.main()
