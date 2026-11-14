#!/usr/bin/env python3
"""Fetch HaGeZi's LG webOS native tracker list and save it as a plain-text domain list."""

import argparse
import sys
import urllib.request
from pathlib import Path

try:
    from scripts.convert import valid_domain
except ImportError:  # run directly as scripts/fetch_lgwebostv.py
    from convert import valid_domain

SOURCE_URL = "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adblock/native.lgwebos.txt"
MIN_DOMAINS = 50  # refuse to overwrite with a suspiciously small/broken download


def parse_adblock(text: str) -> list[str]:
    """Extract domains from AdBlock-style `||domain^` rules, ignoring comments and headers."""
    domains = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("!", "[", "#")):
            continue
        if line.startswith("@@"):  # allowlist exceptions are not blockable domains
            continue
        if line.startswith("||"):
            line = line[2:]
        line = line.split("$", 1)[0].rstrip("^").strip().lower()
        if valid_domain(line):
            domains.add(line)
    return sorted(domains)


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "unifi-external-lists"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8-sig")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=SOURCE_URL)
    parser.add_argument("--output", type=Path, default=Path("lists/lgwebostv.txt"))
    args = parser.parse_args()

    domains = parse_adblock(fetch(args.url))
    if len(domains) < MIN_DOMAINS:
        sys.exit(f"Only {len(domains)} domains parsed from {args.url}; refusing to update {args.output}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(domains) + "\n", encoding="utf-8")
    print(f"Wrote {len(domains)} domains to {args.output}")


if __name__ == "__main__":
    main()
