#!/usr/bin/env python3
"""Validate cards/*.json against schema/v1/card.schema.json and build + validate dist/catalog.json."""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "cards"
CARD_SCHEMA_PATH = ROOT / "schema" / "v1" / "card.schema.json"
CATALOG_SCHEMA_PATH = ROOT / "schema" / "v1" / "catalog.schema.json"
DIST_PATH = ROOT / "dist" / "catalog.json"

SCHEMA_VERSION = "1.1.0"
VALID_CARD_TYPES = {"CREDIT", "DEBIT", "PREPAID"}
VALID_NETWORKS = {"VISA", "MASTERCARD", "AMEX", "UNIONPAY", "MYDEBIT"}
VALID_CYCLES = {"STATEMENT", "CALENDAR", "CAMPAIGN"}
VALID_TIER_BASIS = {"CYCLE_SPEND", "STATEMENT_BALANCE"}
VALID_REWARD_UNITS = {"CASHBACK", "POINTS", "MILES"}
VALID_DAYS = {"MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"}
VALID_CATEGORY_KEYS = {
    "DINING", "GROCERIES", "PHARMACY", "CONVENIENCE", "PETROL", "EWALLET",
    "ONLINE", "OVERSEAS", "CONTACTLESS", "TRAVEL", "INSURANCE", "PARKING",
    "TRANSPORT", "RETAIL", "OTHER",
}
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ISSUER_ID_RE = re.compile(r"^[a-z0-9]+-my$")
SEMVER_V1_RE = re.compile(r"^1\.\d+\.\d+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


def validate_card(card: dict, file_path: Path) -> list[str]:
    errors: list[str] = []
    prefix = file_path.name

    required = [
        "schemaVersion", "id", "cardName", "issuer", "issuerId",
        "cardType", "network", "currency", "cycle", "rules", "sources",
    ]
    for key in required:
        if key not in card:
            errors.append(f"{prefix}: missing required field '{key}'")

    sv = card.get("schemaVersion", "")
    if not isinstance(sv, str) or not SEMVER_V1_RE.match(sv):
        errors.append(f"{prefix}: invalid schemaVersion '{sv}'")

    card_id = card.get("id", "")
    if not isinstance(card_id, str) or not SLUG_RE.match(card_id):
        errors.append(f"{prefix}: invalid id '{card_id}'")
    elif file_path.stem != card_id:
        errors.append(f"{prefix}: filename stem '{file_path.stem}' must match id '{card_id}'")

    issuer_id = card.get("issuerId", "")
    if not isinstance(issuer_id, str) or not ISSUER_ID_RE.match(issuer_id):
        errors.append(f"{prefix}: invalid issuerId '{issuer_id}'")

    if card.get("cardType") not in VALID_CARD_TYPES:
        errors.append(f"{prefix}: invalid cardType '{card.get('cardType')}'")
    if card.get("network") not in VALID_NETWORKS:
        errors.append(f"{prefix}: invalid network '{card.get('network')}'")
    if card.get("currency") != "MYR":
        errors.append(f"{prefix}: currency must be 'MYR'")
    if card.get("cycle") not in VALID_CYCLES:
        errors.append(f"{prefix}: invalid cycle '{card.get('cycle')}'")
    if card.get("tierBasis", "CYCLE_SPEND") not in VALID_TIER_BASIS:
        errors.append(f"{prefix}: invalid tierBasis '{card.get('tierBasis')}'")

    color = card.get("colorHex")
    if color is not None and (not isinstance(color, str) or not HEX_RE.match(color)):
        errors.append(f"{prefix}: invalid colorHex '{color}'")

    rules = card.get("rules", [])
    if not isinstance(rules, list) or not rules:
        errors.append(f"{prefix}: rules must be a non-empty list")
    else:
        for i, rule in enumerate(rules):
            if not isinstance(rule, dict):
                errors.append(f"{prefix}: rule[{i}] must be an object")
                continue
            if rule.get("categoryKey") not in VALID_CATEGORY_KEYS:
                errors.append(f"{prefix}: rule[{i}] invalid categoryKey '{rule.get('categoryKey')}'")
            if not rule.get("categoryName"):
                errors.append(f"{prefix}: rule[{i}] missing categoryName")
            rate = rule.get("ratePercent")
            if not isinstance(rate, (int, float)) or rate < 0:
                errors.append(f"{prefix}: rule[{i}] invalid ratePercent '{rate}'")
            unit = rule.get("rewardUnit", "CASHBACK")
            if unit not in VALID_REWARD_UNITS:
                errors.append(f"{prefix}: rule[{i}] invalid rewardUnit '{unit}'")
            days = rule.get("daysOfWeek")
            if days is not None:
                if not isinstance(days, list) or any(d not in VALID_DAYS for d in days):
                    errors.append(f"{prefix}: rule[{i}] invalid daysOfWeek '{days}'")
            max_redemptions = rule.get("maxRedemptionsPerCycle", 0)
            if not isinstance(max_redemptions, int) or max_redemptions < 0:
                errors.append(f"{prefix}: rule[{i}] invalid maxRedemptionsPerCycle '{max_redemptions}'")
            for dfield in ("validFrom", "validUntil"):
                dval = rule.get(dfield)
                if dval is not None and (not isinstance(dval, str) or not DATE_RE.match(dval)):
                    errors.append(f"{prefix}: rule[{i}] invalid {dfield} '{dval}'")

    sources = card.get("sources", [])
    if not isinstance(sources, list) or not sources:
        errors.append(f"{prefix}: sources must be a non-empty list")
    else:
        for i, src in enumerate(sources):
            if not isinstance(src, dict):
                errors.append(f"{prefix}: sources[{i}] must be an object")
                continue
            url = src.get("url", "")
            if not isinstance(url, str) or not (url.startswith("https://") or url.startswith("http://")):
                errors.append(f"{prefix}: sources[{i}] invalid url '{url}'")
            lv = src.get("lastVerified", "")
            if not isinstance(lv, str) or not DATE_RE.match(lv):
                errors.append(f"{prefix}: sources[{i}] invalid lastVerified '{lv}'")

    return errors


def validate_with_jsonschema(card_files: list[Path], cards: list[dict], catalog: dict) -> list[str]:
    errors: list[str] = []
    try:
        import jsonschema  # type: ignore
        from referencing import Registry, Resource  # type: ignore
    except ImportError:
        return errors

    card_schema = json.loads(CARD_SCHEMA_PATH.read_text(encoding="utf-8"))
    catalog_schema = json.loads(CATALOG_SCHEMA_PATH.read_text(encoding="utf-8"))

    registry = Registry().with_resources([
        (card_schema["$id"], Resource.from_contents(card_schema)),
        (catalog_schema["$id"], Resource.from_contents(catalog_schema)),
    ])

    card_validator = jsonschema.Draft202012Validator(card_schema, registry=registry)
    for path, card in zip(card_files, cards):
        for err in card_validator.iter_errors(card):
            errors.append(f"{path.name}: schema error at {'/'.join(map(str, err.path))}: {err.message}")

    catalog_validator = jsonschema.Draft202012Validator(catalog_schema, registry=registry)
    for err in catalog_validator.iter_errors(catalog):
        errors.append(f"dist/catalog.json: schema error at {'/'.join(map(str, err.path))}: {err.message}")

    return errors


def main() -> int:
    # Sanity-check both schemas are valid JSON
    json.loads(CARD_SCHEMA_PATH.read_text(encoding="utf-8"))
    json.loads(CATALOG_SCHEMA_PATH.read_text(encoding="utf-8"))

    card_files = sorted(CARDS_DIR.glob("*.json"))
    if not card_files:
        print("No card files found in cards/", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    seen_ids: set[str] = set()
    cards: list[dict] = []

    for path in card_files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            all_errors.append(f"{path.name}: JSON parse error: {exc}")
            continue

        errs = validate_card(data, path)
        all_errors.extend(errs)
        cid = data.get("id")
        if cid in seen_ids:
            all_errors.append(f"{path.name}: duplicate card id '{cid}'")
        elif cid:
            seen_ids.add(cid)
        cards.append(data)

    cards_sorted = sorted(cards, key=lambda c: (c.get("cardType", ""), c.get("issuer", "").lower(), c.get("cardName", "").lower()))
    catalog = {
        "$schema": "../schema/v1/catalog.schema.json",
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cardCount": len(cards_sorted),
        "cards": cards_sorted,
    }

    all_errors.extend(validate_with_jsonschema(card_files, cards, catalog))

    if all_errors:
        print("Catalog validation failed:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    DIST_PATH.parent.mkdir(parents=True, exist_ok=True)
    DIST_PATH.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Validated {len(cards_sorted)} cards + catalog against schema v{SCHEMA_VERSION} and built {DIST_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
