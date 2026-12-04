import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path

from scripts.audit_coverage import collect


class CoverageAuditTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.day = dt.date(2026, 12, 4)
        self.src = ["https://example.org/my/cards"]
        self.registry = {
            "universe": {"reviewedOn": None, "sources": self.src},
            "issuers": [
                {"id": key, "name": key, "kind": "bank", "inventory": "docs/coverage/issuer.md",
                 "catalogIssuerIds": [key + "-my"]}
                for key in ("alpha", "beta")
            ],
        }
        self.write("docs/coverage/issuer.md", "# inventory")
        self.write("docs/coverage/audit-registry.json", self.registry)
        self.write("cards/first.json", {"id": "first", "issuerId": "alpha-my"})
        self.review = {
            "issuer": "alpha", "checkedOn": "2026-12-01", "status": "complete",
            "sources": self.src, "notes": "Primary source review", "products": [
                {"id": "first", "name": "First", "availability": "open", "catalogStatus": "partial",
                 "cardIds": ["first"], "sources": self.src},
            ],
        }

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")

    def save_review(self):
        self.write("docs/coverage/reviews/alpha.json", self.review)

    def run_audit(self, stale=90):
        result = collect(self.root, self.day, stale)
        return result, {row["id"]: row for row in result["issuers"]}

    def test_orders_due_and_distinguishes_partial_rewards_from_complete_audit(self):
        self.save_review()
        report, per = self.run_audit()
        self.assertTrue(report["universe"]["due"])
        self.assertEqual([row["id"] for row in report["issuers"]], ["beta", "alpha"])
        self.assertFalse(per["alpha"]["due"])
        self.assertEqual(per["alpha"]["partialCatalogProducts"], ["first"])
        self.assertTrue(per["beta"]["due"])
        self.assertTrue(self.run_audit(stale=3)[1]["alpha"]["due"])

    def test_new_cards_and_unknown_issuers_are_reported_without_failure(self):
        self.save_review()
        self.write("cards/new.json", {"id": "new", "issuerId": "alpha-my"})
        self.write("cards/unknown.json", {"id": "unknown", "issuerId": "other-my"})
        report, per = self.run_audit()
        self.assertEqual(report["unmappedCatalogIssuers"], ["other-my"])
        self.assertEqual(per["alpha"]["unreconciledCatalogCards"], ["new"])
        self.assertTrue(per["alpha"]["due"])

    def test_partial_and_blocked_reviews_remain_due(self):
        for status in ("partial", "blocked"):
            with self.subTest(status=status):
                self.review["status"] = status
                self.save_review()
                self.assertTrue(self.run_audit()[1]["alpha"]["due"])

    def test_rejects_duplicate_product_mapping(self):
        self.review["products"].append({**self.review["products"][0], "id": "second"})
        self.save_review()
        with self.assertRaisesRegex(ValueError, "already belongs"):
            self.run_audit()

    def test_rejects_wrong_issuer_missing_card_future_date_and_non_https(self):
        cases = [
            ("wrong-issuer", {"id": "first", "issuerId": "beta-my"}, "wrong-issuer"),
            ("missing", {"id": "first", "issuerId": "alpha-my"}, "wrong-issuer"),
        ]
        for case, card, expected in cases:
            with self.subTest(case=case):
                self.write("cards/first.json", card)
                if case == "missing":
                    self.review["products"][0]["cardIds"] = ["missing"]
                self.save_review()
                with self.assertRaisesRegex(ValueError, expected):
                    self.run_audit()
        self.review["checkedOn"] = "2026-12-05"
        self.save_review()
        with self.assertRaisesRegex(ValueError, "future"):
            self.run_audit()
        self.review["checkedOn"] = "2026-12-04"
        self.review["sources"] = ["http://example.org"]
        self.save_review()
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            self.run_audit()


if __name__ == "__main__":
    unittest.main()
