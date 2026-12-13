"""Step 1 - Fetch: download every source listed in data/sources.csv into data/raw/<category>/.

Run:  python -m ingestion.fetch            (skips files already downloaded)
      python -m ingestion.fetch --force    (download everything again)

data/sources.csv columns:
    file_name,url,category,title,publisher,format,licence
After downloading, it writes data/raw/source_register.csv (file_name,url,date_collected,...)
which ingestion/ingest.py reads to set each chunk's date.
"""
import argparse, csv, time
from datetime import date
from pathlib import Path

import requests

SOURCES = Path("data/sources.csv")
RAW_DIR = Path("data/raw")
HEADERS = {"User-Agent": "HarvestLankaAI-student-project/1.0 (NIBM HND coursework)"}
REGISTER_FIELDS = ["file_name", "url", "category", "title", "publisher",
                   "format", "licence", "date_collected"]


def read_sources(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("url") and r.get("file_name")]
    names = [r["file_name"] for r in rows]
    dupes = {n for n in names if names.count(n) > 1}
    if dupes:
        raise ValueError(f"duplicate file_name in {path}: {sorted(dupes)}")
    return rows


def download(url: str, dest: Path, tries: int = 3, timeout: int = 60) -> None:
    """Download url to dest, retrying slow or failed requests."""
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout)
            r.raise_for_status()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(r.content)
            return
        except requests.RequestException as e:
            print(f"  attempt {attempt}/{tries} failed: {e}")
            if attempt == tries:
                raise
            time.sleep(5 * attempt)


def load_register(path: Path) -> dict:
    if not path.exists():
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {r["file_name"]: r for r in csv.DictReader(f)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", default=str(SOURCES))
    ap.add_argument("--raw", default=str(RAW_DIR))
    ap.add_argument("--force", action="store_true", help="download again even if the file exists")
    ap.add_argument("--delay", type=float, default=2.0, help="seconds to wait between downloads")
    a = ap.parse_args()

    raw = Path(a.raw)
    reg_path = raw / "source_register.csv"
    register = load_register(reg_path)
    ok, skipped, failed = 0, 0, []

    for row in read_sources(Path(a.sources)):
        dest = raw / (row.get("category") or "general") / row["file_name"]
        if dest.exists() and not a.force:
            skipped += 1
            continue
        print(f"Downloading {row['file_name']} ...")
        try:
            download(row["url"], dest)
        except Exception as e:
            failed.append((row["file_name"], str(e)))
            continue
        register[row["file_name"]] = {**{k: row.get(k, "") for k in REGISTER_FIELDS},
                                      "date_collected": date.today().isoformat()}
        ok += 1
        time.sleep(a.delay)  # be polite to government servers

    raw.mkdir(parents=True, exist_ok=True)
    with open(reg_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=REGISTER_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(register.values())

    print(f"\nDownloaded {ok}, skipped {skipped} (already there), failed {len(failed)}")
    for name, err in failed:
        print(f"  FAILED {name}: {err}  -> download it in your browser instead")


if __name__ == "__main__":
    main()