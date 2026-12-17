"""Step 2 - Ingestion: read PDF/HTML from data/raw, clean, chunk, write chunks.jsonl.

Run:  python -m ingestion.ingest
Put files in data/raw/<category>/ (e.g. data/raw/fertiliser/xyz.pdf). The folder name
becomes the chunk's `category` (usable as a metadata filter).
Optional: data/raw/source_register.csv (written by fetch.py) gives each file's title and
date_collected. The title is put at the start of every chunk.
"""
import argparse, csv, json, re
from datetime import date
from pathlib import Path
import config


def clean_text(text: str) -> str:
    text = text.replace("\u00ad", "")                 # soft hyphen
    text = re.sub(r"-\n(\w)", r"\1", text)            # re-join hyphenated line breaks
    lines = [l.strip() for l in text.splitlines()]
    lines = [l for l in lines if l and not re.fullmatch(r"\d{1,4}", l)]  # drop bare page numbers
    return re.sub(r"[ \t]+", " ", "\n".join(lines)).strip()


def chunk_text(text: str, size: int = 800, overlap: int = 150):
    """Sliding window over characters.
    Ends a chunk at a line break if possible (so table rows are not split), else at a space.
    Starts the next chunk at the beginning of a line or word, never in the middle of a word."""
    if size <= overlap:
        raise ValueError("chunk size must be larger than overlap")
    chunks, start, n = [], 0, len(text)
    while start < n:
        end = min(start + size, n)
        if end < n:
            cut = text.rfind("\n", start + size // 2, end)      # 1st choice: end of a line
            if cut == -1:
                cut = text.rfind(" ", start + size // 2, end)   # 2nd choice: end of a word
            if cut != -1:
                end = cut
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        nxt = max(end - overlap, start + 1)
        if not text[nxt - 1].isspace():                        # we landed inside a line or word
            nl = text.find("\n", nxt, end)
            sp = text.find(" ", nxt, end)
            if nl != -1:
                nxt = nl + 1                                    # start at the next full line
            elif sp != -1:
                nxt = sp + 1                                    # or at the next full word
        start = nxt
    return chunks


def rows_to_text(rows) -> str:
    """Turn table rows (lists of cells) into 'cell | cell' lines.
    - line breaks inside a cell become spaces ('Bitter\\ngourd' -> 'Bitter gourd')
    - an empty first cell repeats the label above it (merged cells in the PDF),
      so every row still says which soil level it belongs to."""
    lines, last_label = [], ""
    for row in rows:
        cells = [" ".join(str(c or "").split()) for c in row]
        if not any(cells):
            continue
        if cells[0]:
            last_label = cells[0]
        else:
            cells[0] = last_label
        lines.append(" | ".join(cells))
    return "\n".join(lines)


def page_text(plumber_page, pypdf_page) -> str:
    """One PDF page as text.
    - Page without tables: use pypdf. It reads two-column pages column by column;
      pdfplumber reads straight across the page and mixes the two columns.
    - Page with tables: use pdfplumber, so table rows become 'cell | cell' lines.
      Text above, between and below the tables is kept in reading order."""
    tables = sorted(plumber_page.find_tables(), key=lambda t: t.bbox[1])  # top to bottom
    if not tables:
        return pypdf_page.extract_text() or ""
    parts, top = [], 0
    for t in tables:
        x0, t_top, x1, t_bottom = t.bbox
        if t_top > top:   # text between the previous table and this one
            parts.append(plumber_page.crop((0, top, plumber_page.width, t_top)).extract_text() or "")
        parts.append(rows_to_text(t.extract()))
        top = t_bottom
    if top < plumber_page.height:  # text below the last table
        parts.append(plumber_page.crop((0, top, plumber_page.width, plumber_page.height)).extract_text() or "")
    return "\n".join(parts)


def read_pdf(path: Path):
    """Read a PDF page by page (see page_text). Falls back to pypdf only if pdfplumber fails."""
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    try:
        import pdfplumber
        with pdfplumber.open(str(path)) as pdf:
            pages = [(i, page_text(p, reader.pages[i - 1])) for i, p in enumerate(pdf.pages, start=1)]
        yield from pages
    except Exception as e:
        print(f"WARNING: pdfplumber failed on {path.name} ({e}); using pypdf instead")
        for i, page in enumerate(reader.pages, start=1):
            yield i, page.extract_text() or ""


def table_to_text(table) -> str:
    """Turn an HTML <table> into one line per row: 'cell | cell | cell'."""
    rows = []
    for tr in table.find_all("tr"):
        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
        if any(cells):                       # skip completely empty rows
            rows.append(" | ".join(cells))
    return "\n".join(rows)


BOILERPLATE = re.compile(r"^(Address\s*:|E-?\s*Mail\s*:|Telephone\s*:|Fax\s*:|Facebook$)", re.I)
MENU_SCRIPT = re.compile(r"[\u0B80-\u0BFF\u0D80-\u0DFF\s]+")   # Tamil and Sinhala letters only


def remove_boilerplate(text: str) -> str:
    """Drop website clutter: contact lines and the short Sinhala/Tamil language links."""
    keep = []
    for line in text.splitlines():
        s = line.strip()
        if BOILERPLATE.match(s):
            continue
        if s and len(s) <= 10 and MENU_SCRIPT.fullmatch(s):
            continue
        keep.append(line)
    return "\n".join(keep)


def read_html(path: Path):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        tag.decompose()
    for table in reversed(soup.find_all("table")):   # inner tables first, then outer
        table.replace_with("\n" + table_to_text(table) + "\n")
    yield 1, remove_boilerplate(soup.get_text("\n"))


def load_register(raw_dir: Path) -> dict:
    """Read data/raw/source_register.csv (written by fetch.py) into {file_name: row}.
    Each row has the document's title and date_collected."""
    reg = raw_dir / "source_register.csv"
    out = {}
    if reg.exists():
        with open(reg, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("file_name"):
                    out[row["file_name"]] = row
    return out


def iter_files(raw_dir: Path):
    for p in sorted(raw_dir.rglob("*")):
        if p.suffix.lower() in {".pdf", ".html", ".htm"}:
            yield p


def build_chunks(raw_dir: Path, size: int, overlap: int):
    register = load_register(raw_dir)
    for path in iter_files(raw_dir):
        rel = path.relative_to(raw_dir)
        category = rel.parts[0] if len(rel.parts) > 1 else "general"
        info = register.get(path.name, {})
        collected = info.get("date_collected") or date.fromtimestamp(path.stat().st_mtime).isoformat()
        # Title from the register; if missing, use the file name (underscores -> spaces).
        title = (info.get("title") or "").strip() or path.stem.replace("_", " ")
        reader = read_pdf if path.suffix.lower() == ".pdf" else read_html
        try:
            pages = list(reader(path))
        except Exception as e:  # keep going if one file is broken
            print(f"WARNING: could not read {path}: {e}")
            continue
        for page_no, raw in pages:
            text = clean_text(raw)
            for i, piece in enumerate(chunk_text(text, size, overlap)):
                # Title first, so keyword search can find a chunk by what the document is about
                # (e.g. a table chunk whose rows never say "rainfed" or "dry zone").
                yield {"chunk_id": f"{path.stem}-p{page_no}-{i}", "text": f"Title: {title}\n{piece}",
                       "source": path.name, "page": page_no,
                       "category": category, "date": collected}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(config.RAW_DIR))
    ap.add_argument("--out", default=str(config.CHUNKS_PATH))
    ap.add_argument("--size", type=int, default=config.CHUNK_SIZE)
    ap.add_argument("--overlap", type=int, default=config.CHUNK_OVERLAP)
    a = ap.parse_args()
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(out, "w", encoding="utf-8") as f:
        for ch in build_chunks(Path(a.raw), a.size, a.overlap):
            f.write(json.dumps(ch, ensure_ascii=False) + "\n"); n += 1
    print(f"Wrote {n} chunks to {out}")


if __name__ == "__main__":
    main()