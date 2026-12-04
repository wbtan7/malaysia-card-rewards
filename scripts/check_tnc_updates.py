#!/usr/bin/env python3
"""Check issuer T&C URLs for content changes via SHA-256 hash comparison."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "cards"

SCRIPT_STYLE_RE = re.compile(r"<(script|style)[^>]*>.*?</\1>", re.IGNORECASE | re.DOTALL)
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def fetch_normalized_hash(url: str, timeout: int = 20) -> tuple[str | None, str | None]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "MalaysiaCardRewardsBot/1.0 (+https://github.com/wbtan7/malaysia-card-rewards)",
            "Accept": "text/html,application/pdf,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            ctype = resp.headers.get("Content-Type", "").lower()
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return None, str(exc)

    if "pdf" in ctype or url.lower().endswith(".pdf"):
        digest = hashlib.sha256(raw).hexdigest()
        return digest, None

    text = raw.decode("utf-8", errors="ignore")
    text = SCRIPT_STYLE_RE.sub(" ", text)
    text = TAG_RE.sub(" ", text)
    text = WS_RE.sub(" ", text).strip()
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return digest, None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--update-hashes", action="store_true", help="Write fetched hashes into cards/*.json")
    parser.add_argument("--report", type=Path, help="Optional Markdown report output path")
    args = parser.parse_args()

    checked: dict[str, tuple[str | None, str | None]] = {}
    source_count = stored_baseline_count = 0
    today = dt.datetime.now(dt.timezone.utc).date()
    expiry_labels: dict[tuple[str, str], set[str]] = {}
    changed: list[str] = []
    baseline_missing: list[str] = []
    errors: list[str] = []

    for path in sorted(CARDS_DIR.glob("*.json")):
        card = json.loads(path.read_text(encoding="utf-8"))
        modified = False
        for rule in card.get("rules", []):
            valid_until = rule.get("validUntil")
            if valid_until and 0 <= (dt.date.fromisoformat(valid_until) - today).days <= 30:
                expiry_labels.setdefault((valid_until, card["cardName"]), set()).add(rule["categoryName"])
        for src in card.get("sources", []):
            url = src["url"]
            old_hash = src.get("contentHash")
            source_count += 1
            stored_baseline_count += bool(old_hash)
            if url not in checked:
                checked[url] = fetch_normalized_hash(url)
            new_hash, err = checked[url]
            if err:
                errors.append(f"- **{card['cardName']}** (`{path.name}`): failed to fetch {url} — `{err}`")
                continue
            if not old_hash:
                baseline_missing.append(f"- **{card['cardName']}** (`{path.name}`): baseline hash `{new_hash[:12]}` for {url}")
                if args.update_hashes:
                    src["contentHash"] = new_hash
                    modified = True
            elif old_hash != new_hash:
                changed.append(
                    f"- **{card['cardName']}** (`{path.name}`): T&C changed (`{old_hash[:12]}` → `{new_hash[:12]}`) — {url}"
                )
                if args.update_hashes:
                    src["contentHash"] = new_hash
                    modified = True

        if modified:
            path.write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    failed_urls = sum(bool(error) for _, error in checked.values())
    lines = [
        "# Weekly T&C Watcher Report", "",
        f"- Source references: {source_count}; distinct URLs fetched: {len(checked)}.",
        f"- Stored baseline coverage: {stored_baseline_count}/{source_count} source references.",
        f"- Failed URL fetches: {failed_urls}; changed baselines: {len(changed)} references.", "",
    ]
    if not stored_baseline_count:
        lines.extend(["**No stored baselines. This run cannot detect a terms change.**", ""])
    if expiry_labels:
        lines.extend(["## Cataloged expiries in the next 30 days", ""])
        for (end, name), labels in sorted(expiry_labels.items()):
            lines.append(f"- {end}: **{name}** ({', '.join(sorted(labels))})")
        lines.append("")
    if changed:
        lines += ["## Changed T&C Documents", *changed, ""]
    if baseline_missing:
        lines += ["## Sources Missing Baseline Hash", *baseline_missing, ""]
    if errors:
        lines += ["## Unreachable Sources", *errors, ""]
    if not changed and not baseline_missing and not errors:
        lines.append("All card T&C sources matched their stored SHA-256 hashes.")

    report_text = "\n".join(lines) + "\n"
    if args.report:
        args.report.write_text(report_text, encoding="utf-8")
    print(report_text)

    # Exit with code 2 when real changes are detected so CI can open an issue
    return 2 if changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
