#!/usr/bin/env python3
"""Plan and validate evidence-backed coverage reviews; never fetch or edit cards."""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
BASE = Path("docs/coverage")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
KINDS = {"bank", "dfi", "non-bank"}
REVIEW_STATES = {"complete", "partial", "blocked"}
AVAILABILITY = {"open", "issuer-listed", "restricted", "closed", "unknown"}
CATALOG_STATES = {"catalog", "partial", "inventory-only", "no-reward"}


def read_object(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name}: expected a JSON object")
    return value


def slug(value) -> bool:
    return isinstance(value, str) and bool(SLUG.fullmatch(value))


def source_list(values, label: str, *, required: bool = True) -> list[str]:
    if not isinstance(values, list) or (required and not values):
        raise ValueError(f"{label}: expected {'non-empty ' if required else ''}source URLs")
    for value in values:
        url = urlsplit(value) if isinstance(value, str) else None
        if not url or url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError(f"{label}: source must be a public HTTPS URL without credentials")
    return values


def checked_date(value, as_of: dt.date, label: str) -> dt.date:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError(f"{label}: use YYYY-MM-DD")
    day = dt.date.fromisoformat(value)
    if day > as_of:
        raise ValueError(f"{label}: future review date {day}")
    return day


def valid_slug_list(values, label: str) -> list[str]:
    if not isinstance(values, list) or any(not slug(v) for v in values):
        raise ValueError(f"{label}: expected a list of IDs")
    if len(set(values)) != len(values):
        raise ValueError(f"{label}: duplicate ID")
    return values


def collect(root: Path, as_of: dt.date, stale_days: int) -> dict:
    registry = read_object(root / BASE / "audit-registry.json")
    universe = registry["universe"]
    source_list(universe["sources"], "universe")
    last = universe["reviewedOn"]
    day = checked_date(last, as_of, "universe") if last is not None else None
    result = {
        "asOf": as_of.isoformat(),
        "universe": {**universe, "due": day is None or (as_of - day).days >= stale_days},
        "issuers": [],
        "unmappedCatalogIssuers": [],
    }

    groups, owners = {}, {}
    for entry in registry["issuers"]:
        key = entry["id"]
        if not slug(key) or key in groups or entry["kind"] not in KINDS:
            raise ValueError(f"invalid or duplicate issuer group: {key}")
        if not isinstance(entry["name"], str) or not entry["name"].strip():
            raise ValueError(f"{key}: issuer name is required")
        inventory = entry["inventory"]
        if not re.fullmatch(r"docs/coverage/[a-z0-9-]+\.md", inventory) or not (root / inventory).is_file():
            raise ValueError(f"{key}: inventory must name an existing docs/coverage Markdown file")
        source_list(entry.get("sources", []), key, required=False)
        for issuer_id in valid_slug_list(entry["catalogIssuerIds"], key):
            if issuer_id in owners:
                raise ValueError(f"{issuer_id}: both {key} and {owners[issuer_id]} claim the catalog issuer")
            owners[issuer_id] = key
        groups[key] = entry

    catalog = {}
    keys_to_cards = collections.defaultdict(set)
    unmapped = set()
    for path in sorted((root / "cards").glob("*.json")):
        card = read_object(path)
        key, issuer = card["id"], card["issuerId"]
        if key != path.stem or key in catalog:
            raise ValueError(f"{path.name}: invalid or duplicate catalog card ID")
        catalog[key] = card
        if issuer in owners:
            keys_to_cards[owners[issuer]].add(key)
        else:
            unmapped.add(issuer)

    reviews = {}
    for path in sorted((root / BASE / "reviews").glob("*.json")):
        review = read_object(path)
        key = review["issuer"]
        if key != path.stem or key not in groups:
            raise ValueError(f"{path.name}: check review filename and issuer registry")
        checked_date(review["checkedOn"], as_of, key)
        if review["status"] not in REVIEW_STATES:
            raise ValueError(f"{key}: invalid review status")
        source_list(review["sources"], key)
        if not isinstance(review.get("notes"), str) or not review["notes"].strip():
            raise ValueError(f"{key}: explain review scope, evidence limits or blockers")

        products, linked_ids = set(), set()
        for product in review["products"]:
            product_id = product["id"]
            label = f"{key}/{product_id}"
            if not slug(product_id) or product_id in products:
                raise ValueError(f"{label}: invalid or duplicate product ID")
            products.add(product_id)
            if not isinstance(product["name"], str) or not product["name"].strip():
                raise ValueError(f"{label}: product name is required")
            if product["availability"] not in AVAILABILITY or product["catalogStatus"] not in CATALOG_STATES:
                raise ValueError(f"{label}: invalid availability or catalog status")
            source_list(product["sources"], label)
            ids = set(valid_slug_list(product["cardIds"], label))
            if (product["catalogStatus"] in {"catalog", "partial"}) != bool(ids):
                raise ValueError(f"{label}: catalog or partial status requires IDs; other states must have none")
            if ids - keys_to_cards[key]:
                raise ValueError(f"{label}: missing or wrong-issuer catalog IDs: {', '.join(sorted(ids - keys_to_cards[key]))}")
            if ids & linked_ids:
                raise ValueError(f"{label}: catalog card ID already belongs to another product")
            linked_ids.update(ids)
        reviews[key] = review, linked_ids

    for key, entry in groups.items():
        review, linked = reviews.get(key, ({}, set()))
        status, checked_on = review.get("status", "unreviewed"), review.get("checkedOn")
        missing = sorted(keys_to_cards[key] - linked)
        age = (as_of - dt.date.fromisoformat(checked_on)).days if checked_on else None
        products = review.get("products", [])
        result["issuers"].append({
            **entry,
            "checkedOn": checked_on,
            "status": status,
            "due": status != "complete" or age >= stale_days or bool(missing),
            "productsReviewed": len(products),
            "inventoryOnlyProducts": sorted(p["id"] for p in products if p["catalogStatus"] == "inventory-only"),
            "partialCatalogProducts": sorted(p["id"] for p in products if p["catalogStatus"] == "partial"),
            "catalogCards": len(keys_to_cards[key]),
            "unreconciledCatalogCards": missing,
        })
    result["issuers"].sort(key=lambda row: (not row["due"], row["checkedOn"] or "", row["id"]))
    result["unmappedCatalogIssuers"] = sorted(unmapped)
    return result


def markdown(report: dict) -> str:
    rows = report["issuers"]
    lines = [
        "# Malaysia card coverage review queue",
        "",
        f"Snapshot: {report['asOf']}. Due: {report['dueIssuerCount']} / {report['trackedIssuerCount']} tracked groups.",
        "Local queue only: this report has not checked live bank sites.",
        "",
        f"Regulator / issuer-universe reconciliation: {'due' if report['universe']['due'] else 'current'}.",
        *[f"- {url}" for url in report["universe"]["sources"]],
        "",
    ]
    if report["unmappedCatalogIssuers"]:
        lines.extend(["Catalog issuer IDs missing from the registry: " + ", ".join(report["unmappedCatalogIssuers"]), ""])
    lines.extend(["| Issuer | Review state | Last attempt | Catalog cards mapped to products | Inventory-only / partial products | Inventory |",
                  "| --- | --- | --- | ---: | ---: | --- |"])
    for row in rows:
        name = row["name"].replace("|", r"\|").replace("\n", " ")
        total = row["catalogCards"]
        mapped = total - len(row["unreconciledCatalogCards"])
        lines.append(f"| {name} ({row['id']}) | {row['status']}{' / due' if row['due'] else ''} | "
                     f"{row['checkedOn'] or 'none'} | {mapped}/{total} | {len(row['inventoryOnlyProducts'])}/{len(row['partialCatalogProducts'])} | {row['inventory']} |")
    return "\n".join(lines) + "\n"


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return parsed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--due", action="store_true", help="Only show groups due for an evidence review")
    parser.add_argument("--limit", type=positive_int, help="Cap displayed groups (oldest due first)")
    parser.add_argument("--issuer", help="Show one issuer registry ID")
    parser.add_argument("--stale-days", type=positive_int, default=90)
    parser.add_argument("--as-of", type=dt.date.fromisoformat, default=dt.datetime.now(dt.timezone.utc).date())
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--check", action="store_true", help="Validate local records; open coverage gaps do not fail")
    args = parser.parse_args(argv)
    try:
        report = collect(ROOT, args.as_of, args.stale_days)
        rows = report["issuers"]
        report["trackedIssuerCount"] = len(rows)
        report["dueIssuerCount"] = sum(row["due"] for row in rows)
        if args.issuer and not any(row["id"] == args.issuer for row in rows):
            raise ValueError(f"unknown issuer: {args.issuer}")
        if args.check:
            print(f"Coverage registry validated: {len(rows)} groups ({report['dueIssuerCount']} due).")
            return 0
        report["issuers"] = [
            row for row in rows if (not args.issuer or row["id"] == args.issuer) and (not args.due or row["due"])
        ][:args.limit]
        print(json.dumps(report, ensure_ascii=False, indent=2) if args.format == "json" else markdown(report), end="\n")
    except (KeyError, TypeError, ValueError, OSError) as exc:
        print(f"Coverage audit: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
