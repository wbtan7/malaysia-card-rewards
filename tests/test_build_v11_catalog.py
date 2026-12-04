import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.build_v11_catalog import build_catalog

REPO_ROOT = Path(__file__).resolve().parents[1]


class BuildV11CatalogTests(unittest.TestCase):
    def _make_workspace(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        shutil.copytree(REPO_ROOT / "schema" / "v1.1", root / "schema" / "v1.1")
        (root / "programs" / "v1.1").mkdir(parents=True, exist_ok=True)
        return root

    def test_empty_programs_dir_builds_valid_zero_catalog(self):
        root = self._make_workspace()
        catalog = build_catalog(root)
        self.assertEqual(catalog["schemaVersion"], "1.1.0")
        self.assertEqual(catalog["kind"], "REWARD_PROGRAM_CATALOG")
        self.assertEqual(catalog["programCount"], 0)
        self.assertEqual(catalog["programs"], [])

    def test_valid_program_builds_sorted_catalog(self):
        root = self._make_workspace()
        for fixture in ("hsbc.json", "tng.json"):
            data = json.loads((REPO_ROOT / "tests" / "fixtures" / "rewards_v11" / fixture).read_text(encoding="utf-8"))
            (root / "programs" / "v1.1" / f"{data['cardId']}.json").write_text(
                json.dumps(data), encoding="utf-8"
            )
        catalog = build_catalog(root)
        self.assertEqual(catalog["programCount"], 2)
        self.assertEqual([p["cardId"] for p in catalog["programs"]], sorted(p["cardId"] for p in catalog["programs"]))

    def test_rejects_filename_card_id_mismatch(self):
        root = self._make_workspace()
        data = json.loads((REPO_ROOT / "tests" / "fixtures" / "rewards_v11" / "tng.json").read_text(encoding="utf-8"))
        (root / "programs" / "v1.1" / "wrong-name.json").write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "must match cardId"):
            build_catalog(root)


if __name__ == "__main__":
    unittest.main()
