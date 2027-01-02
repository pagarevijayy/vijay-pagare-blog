#!/usr/bin/env python3
"""Check portfolio/site metadata freshness, internal links, and live URLs.

Usage:
  python3 scripts/check_drift.py
  python3 scripts/check_drift.py --check-links
  python3 scripts/check_drift.py --check-links --check-urls --strict-stale
"""

from __future__ import annotations

import argparse
import datetime as dt
import html.parser
import json
import re
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = ROOT / "data" / "profile.toml"
PROJECTS_DIR = ROOT / "content" / "projects"
PUBLIC_DIR = ROOT / "public"
VERCEL_CONFIG = ROOT / "vercel.json"

VALID_STATUSES = {"Active", "In Progress", "Shipped", "Paused", "Archived"}
VALID_VISIBILITY = {"public", "private"}
RETIRED_STRINGS = ("weekly.technologypro.in", "ezcreatives.technologypro.in")


def parse_toml_front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("+++"):
        raise ValueError(f"{path.relative_to(ROOT)}: expected TOML front matter (+++)")
    parts = text.split("+++", 2)
    if len(parts) < 3:
        raise ValueError(f"{path.relative_to(ROOT)}: unclosed TOML front matter")
    return tomllib.loads(parts[1])


def parse_iso_date(val: object) -> dt.date | None:
    if isinstance(val, dt.date):
        return val
    if isinstance(val, str):
        try:
            return dt.date.fromisoformat(val.strip()[:10])
        except ValueError:
            return None
    return None


def load_vercel_redirects() -> list[re.Pattern[str]]:
    if not VERCEL_CONFIG.exists():
        return []
    data = json.loads(VERCEL_CONFIG.read_text(encoding="utf-8"))
    patterns: list[re.Pattern[str]] = []
    for rule in data.get("redirects", []):
        src = rule.get("source", "")
        if src:
            patterns.append(re.compile(f"^{src}/?$"))
    return patterns


class HrefExtractor(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        for k, v in attrs:
            if k == "href" and v:
                self.hrefs.append(v)


def internal_target_exists(href: str, redirects: list[re.Pattern[str]]) -> bool:
    clean = href.split("#", 1)[0].split("?", 1)[0]
    if not clean or clean == "/":
        return (PUBLIC_DIR / "index.html").exists()
    if clean.startswith("/_vercel/"):
        return True
    if any(p.match(clean) for p in redirects):
        return True

    rel = clean.lstrip("/")
    candidate = PUBLIC_DIR / rel
    if candidate.is_file():
        return True
    if (candidate / "index.html").is_file():
        return True
    return False


def check_url(url: str, timeout: float = 10.0) -> tuple[str, str]:
    headers = {"User-Agent": "vijaypagare-drift-check/1.0 (+https://www.vijaypagare.in)"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return ("ok", f"HTTP {resp.status}")
        except urllib.error.HTTPError as exc:
            if exc.code == 405 and method == "HEAD":
                continue
            if exc.code in (403, 429, 999):
                return ("warn", f"HTTP {exc.code} (likely bot protection)")
            return ("error", f"HTTP {exc.code}")
        except Exception as exc:  # noqa: BLE001
            if method == "HEAD":
                continue
            return ("error", str(exc))
    return ("error", "unreachable")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-stale-days", type=int, default=60)
    parser.add_argument("--profile-stale-days", type=int, default=45)
    parser.add_argument("--check-links", action="store_true", help="Verify internal links in public/")
    parser.add_argument("--check-urls", action="store_true", help="Check live_url/github_url HTTP status")
    parser.add_argument("--strict-stale", action="store_true", help="Fail exit code on staleness warnings")
    args = parser.parse_args()

    today = dt.date.today()
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Profile data validation
    if not PROFILE_PATH.exists():
        errors.append("Missing data/profile.toml")
    else:
        profile = tomllib.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        for key in ("name", "career_start_year", "career_start_month", "last_reviewed", "metrics", "capabilities"):
            if key not in profile:
                errors.append(f"data/profile.toml: missing required key '{key}'")
        reviewed = parse_iso_date(profile.get("last_reviewed"))
        if not reviewed:
            errors.append("data/profile.toml: invalid 'last_reviewed' ISO date")
        else:
            age = (today - reviewed).days
            if age > args.profile_stale_days:
                warnings.append(
                    f"data/profile.toml: last_reviewed is {age}d old ({reviewed}) — schedule a 15-min review"
                )

    # 2. Retired URL check
    for target in (ROOT / "hugo.toml", VERCEL_CONFIG, *list((ROOT / "content").rglob("*.md"))):
        if not target.exists():
            continue
        text = target.read_text(encoding="utf-8")
        for retired in RETIRED_STRINGS:
            if retired in text:
                errors.append(f"{target.relative_to(ROOT)}: references retired URL '{retired}'")

    # 3. Project front matter validation
    urls_to_check: list[tuple[str, str]] = []
    project_files = sorted(p for p in PROJECTS_DIR.glob("*.md") if p.name != "_index.md")
    if not project_files:
        errors.append("No project files found under content/projects/")

    for path in project_files:
        rel = path.relative_to(ROOT)
        try:
            fm = parse_toml_front_matter(path)
        except Exception as exc:  # noqa: BLE001
            errors.append(str(exc))
            continue

        for req_key in ("title", "description", "status", "last_synced", "visibility"):
            if not fm.get(req_key):
                errors.append(f"{rel}: missing required front matter '{req_key}'")

        status = fm.get("status")
        if status and status not in VALID_STATUSES:
            errors.append(f"{rel}: invalid status '{status}' (expected one of {sorted(VALID_STATUSES)})")

        vis = fm.get("visibility")
        if vis and vis not in VALID_VISIBILITY:
            errors.append(f"{rel}: invalid visibility '{vis}' (expected public|private)")

        if vis == "private" and not (fm.get("case_study") or fm.get("live_url")):
            errors.append(f"{rel}: private project must set 'case_study' or 'live_url' as proof")

        synced = parse_iso_date(fm.get("last_synced"))
        if fm.get("last_synced") and not synced:
            errors.append(f"{rel}: invalid last_synced ISO date '{fm.get('last_synced')}'")

        if status in ("Active", "In Progress"):
            if not fm.get("milestone"):
                warnings.append(f"{rel}: Active/In Progress project is missing 'milestone'")
            if synced:
                age = (today - synced).days
                if age > args.max_stale_days:
                    warnings.append(
                        f"{rel}: '{status}' project last_synced {age}d ago ({synced}) — sync or mark Paused/Shipped"
                    )

        if args.check_urls:
            for key in ("live_url", "github_url"):
                val = fm.get(key)
                if isinstance(val, str) and val.startswith("http"):
                    urls_to_check.append((f"{rel} ({key})", val))

    # 4. Internal link check against built public/
    if args.check_links:
        if not PUBLIC_DIR.exists():
            errors.append("public/ directory does not exist — run hugo build before --check-links")
        else:
            redirects = load_vercel_redirects()
            broken_seen: set[tuple[str, str]] = set()
            for html_file in sorted(PUBLIC_DIR.rglob("*.html")):
                parser_html = HrefExtractor()
                parser_html.feed(html_file.read_text(encoding="utf-8", errors="ignore"))
                src_rel = str(html_file.relative_to(PUBLIC_DIR))
                for href in parser_html.hrefs:
                    if not href.startswith("/") or href.startswith("//"):
                        continue
                    if not internal_target_exists(href, redirects):
                        pair = (src_rel, href)
                        if pair not in broken_seen:
                            broken_seen.add(pair)
                            errors.append(f"public/{src_rel}: broken internal link '{href}'")

    # 5. External URL liveness check
    if args.check_urls and urls_to_check:
        for label, url in urls_to_check:
            level, detail = check_url(url)
            if level == "error":
                errors.append(f"{label}: {url} -> {detail}")
            elif level == "warn":
                warnings.append(f"{label}: {url} -> {detail}")

    # Report
    print(f"Checked {len(project_files)} projects against {PROFILE_PATH.relative_to(ROOT)} (as of {today}).")
    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings:
            print(f"  [WARN] {w}")
    if errors:
        print(f"\nErrors ({len(errors)}):")
        for e in errors:
            print(f"  [ERR]  {e}")
        return 1
    if args.strict_stale and warnings:
        print("\nFailing due to --strict-stale.")
        return 1

    print("\nOK — no drift errors found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
