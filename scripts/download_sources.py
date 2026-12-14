"""Download the sources listed in data/sources.csv into data/raw/<category>/.

Usage:
    python scripts/download_sources.py --category pest
"""
import argparse
import csv
import time
from pathlib import Path

import requests

SOURCES = Path("data/sources.csv")

# Some government sites reject requests that do not look like a browser.
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--category", required=True, help="category column value, e.g. pest")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between requests")
    args = parser.parse_args()

    out_dir = Path("data/raw") / args.category
    out_dir.mkdir(parents=True, exist_ok=True)

    with SOURCES.open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["category"] == args.category]

    if not rows:
        print(f"no rows with category={args.category} in {SOURCES}")
        return

    print(f"{len(rows)} sources found for category={args.category}")

    for row in rows:
        target = out_dir / row["file_name"]
        if target.exists():
            print(f"skip (already there): {target.name}")
            continue

        try:
            response = requests.get(row["url"], headers=HEADERS, timeout=60)
            response.raise_for_status()
        except requests.RequestException as error:
            print(f"FAILED {row['file_name']}: {error}")
            continue

        target.write_bytes(response.content)
        print(f"saved {target.name} ({len(response.content)} bytes)")

        # Be polite to the server.
        time.sleep(args.delay)


if __name__ == "__main__":
    main()
