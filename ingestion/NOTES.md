# Ingestion notes (Fernando)

Decisions made while building the ingestion pipeline (`ingestion/fetch.py`, `ingestion/ingest.py`),
and the reasons for them. Tested on the fertiliser (irrigated paddy) documents, 13 Dec 2026.

## 1. Getting the documents

- `data/sources.csv` lists every source: file name, URL, category, title, publisher, format, licence.
- `python -m ingestion.fetch` downloads each URL into `data/raw/<category>/`, waits 2 seconds
  between downloads, retries slow ones 3 times, and skips files already downloaded.
- It writes `data/raw/source_register.csv` with the date each file was collected.
  `ingest.py` reads this file, so every chunk gets the real collection date.
- Raw files are not committed to Git. Only the list of URLs (`data/sources.csv`) is.

**Problem found:** the DOA digital library (`dl-doa.nsf.gov.lk`) refused every connection
(SSL error in Python and curl, "connection closed" in the browser) on 13 Dec 2026.
Those 5 papers were replaced with RRDI pages on `doa.gov.lk` and one open-access paper.

## 2. HTML pages

- **Tables:** `soup.get_text()` put every table cell on its own line, so a fertiliser amount
  lost its link to its soil level. `table_to_text()` now writes each table row as one line:
  `cell | cell | cell`.
- **Website clutter:** every RRDI page started with the address, e-mail, telephone, fax,
  "Facebook" and the Sinhala/Tamil language links. `remove_boilerplate()` removes these lines.
  It only removes Sinhala/Tamil lines of 10 characters or less, so real Sinhala text is kept.

## 3. PDF tables: pypdf vs pdfplumber

We compared pypdf and pdfplumber on pages 16-18 of the DOA soil-test guide
(`doa_soil_test_ssfr_2018.pdf`).

- **pypdf** kept simple tables readable (Table 1), but flattened Table 2
  (potassium for rice by zone): its column headings were spread over 10 lines, so it was
  impossible to tell which number belonged to "dry zone, irrigated".
- **pdfplumber** found the table cells correctly.

**Decision:** use pdfplumber. Table areas are written as `cell | cell` rows, line breaks inside
a cell become spaces, and an empty first cell repeats the label above it (merged cells), so every
row still says which soil level it belongs to. The rest of the page is read as normal text, in
reading order. If pdfplumber fails on a file, the code falls back to pypdf.

## 4. Chunk boundaries

Chunks used to end at the nearest space, which cut table rows in half and started the next chunk
in the middle of a word. `chunk_text()` now ends a chunk at a line break when it can (each table
row is one line) and starts the next chunk at the beginning of a line or word.

## 5. Chunk size

Tested on 11 fertiliser documents:

| Size / overlap | Chunks | Table 2 page (soil-test guide) | RRDI irrigated dry-zone table |
|---|---|---|---|
| 500 / 100 | 905 | 3 chunks | split into 2 chunks |
| **800 / 150** | **558** | **2 chunks** | **1 chunk** |
| 1200 / 200 | 386 | 2 chunks | 1 chunk |

**Decision: 800 characters with 150 overlap** (`CHUNK_SIZE=800`, `CHUNK_OVERLAP=150` in `.env`).

- At 500, the key RRDI irrigated dry-zone fertiliser table was split, so a search could return
  rates without their headings.
- At 800, that table stays in one chunk, and Table 2 splits only between whole rows, with the
  header row repeated by the overlap.
- 1200 kept the tables no better than 800, but each chunk mixes more topics (less precise search)
  and makes the LLM prompt longer (Groq free-tier limits).

## 6. Known issues

- The FAO bulletin "Fertilizer use by crop" gives about 60% of the fertiliser chunks, and most of
  it is about other countries. It may push Sri Lankan sources down in search results.
  To discuss with the retrieval work.
- The RRDI irrigated dry-zone page shows the first potassium row as `>40 mg/kg`, which looks like
  a typo on the DOA site (probably `<40`). We keep the official text unchanged; the knowledge
  graph team should check it before using it.
- Chunk `page` numbers are the PDF page numbers (as shown in a PDF viewer), not the numbers
  printed on the page. Example: Table 2 is PDF page 17, printed page 9.
