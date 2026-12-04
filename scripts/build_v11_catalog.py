#!/usr/bin/env python3
"""Validate programs/v1.1/*.json against schema/v1.1 and build dist/v1.1/catalog.json."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.evaluate_rewards_v11 import validate_program

PROGRAMS_DIR = ROOT / "programs" / "v1.1"
PROGRAM_SCHEMA_PATH = ROOT / "schema" / "v1.1" / "reward-program.schema.json"
CATALOG_SCHEMA_PATH = ROOT / "schema" / "v1.1" / "catalog.schema.json"
DIST_PATH = ROOT / "dist" / "v1.1" / "catalog.json"

SCHEMA_VERSION = "1.1.0"
CATALOG_KIND = "REWARD_PROGRAM_CATALOG"
PROGRAM_SCHEMA_URI = "https://raw.githubusercontent.com/wbtan7/malaysia-card-rewards/main/schema/v1.1/reward-program.schema.json"


def build_catalog(root: Path = ROOT) -> dict:
    programs_dir = root / "programs" / "v1.1"
    program_schema = json.loads((root / "schema" / "v1.1" / "reward-program.schema.json").read_text(encoding="utf-8"))
    catalog_schema = json.loads((root / "schema" / "v1.1" / "catalog.schema.json").read_text(encoding="utf-8"))

    registry = Registry().with_resources([
        (PROGRAM_SCHEMA_URI, Resource.from_contents(program_schema)),
        ("reward-program.schema.json", Resource.from_contents(program_schema)),
        (catalog_schema["$id"], Resource.from_contents(catalog_schema)),
    ])
    catalog_validator = Draft202012Validator(catalog_schema, registry=registry, format_checker=FormatChecker())

    program_files = sorted(programs_dir.glob("*.json")) if programs_dir.exists() else []
    programs: list[dict] = []
    seen_ids: set[str] = set()

    for path in program_files:
        data = json.loads(path.read_text(encoding="utf-8"))
        validate_program(data)
        card_id = data["cardId"]
        if path.stem != card_id:
            raise ValueError(f"{path.name}: filename stem '{path.stem}' must match cardId '{card_id}'")
        if card_id in seen_ids:
            raise ValueError(f"{path.name}: duplicate cardId '{card_id}'")
        seen_ids.add(card_id)
        programs.append(data)

    programs_sorted = sorted(programs, key=lambda p: p["cardId"])
    catalog = {
        "$schema": "../../schema/v1.1/catalog.schema.json",
        "schemaVersion": SCHEMA_VERSION,
        "kind": CATALOG_KIND,
        "generatedAt": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "programCount": len(programs_sorted),
        "programs": programs_sorted,
    }
    catalog_validator.validate(catalog)
    return catalog


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate programs/v1.1 and verify dist/v1.1/catalog.json matches (ignoring generatedAt)",
    )
    args = parser.parse_args(argv)

    try:
        catalog = build_catalog(ROOT)
    except Exception as exc:
        print(f"v1.1 catalog validation failed: {exc}", file=sys.stderr)
        return 1

    if args.check:
        if not DIST_PATH.exists():
            print(f"{DIST_PATH.relative_to(ROOT)} is missing. Run `python3 scripts/build_v11_catalog.py`.", file=sys.stderr)
            return 1
        existing = json.loads(DIST_PATH.read_text(encoding="utf-8"))
        cur = dict(catalog)
        cur.pop("generatedAt", None)
        existing.pop("generatedAt", None)
        if cur != existing:
            print(f"{DIST_PATH.relative_to(ROOT)} is out of date. Run `python3 scripts/build_v11_catalog.py`.", file=sys.stderr)
            return 1
        print(f"Validated {catalog['programCount']} v1.1 programs; {DIST_PATH.relative_to(ROOT)} is up to date.")
        return 0

    DIST_PATH.parent.mkdir(parents=True, exist_ok=True)
    DIST_PATH.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Validated {catalog['programCount']} v1.1 programs and built {DIST_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
