from ingestion.ingest import clean_text, chunk_text, build_chunks, rows_to_text

def test_clean_removes_page_numbers_and_joins_hyphens():
    out = clean_text("fertil-\niser rate\n12\n\nnext   line")
    assert "fertiliser rate" in out and "\n12\n" not in out

def test_chunk_overlap_and_size():
    text = "word " * 500
    chunks = chunk_text(text, size=200, overlap=40)
    assert len(chunks) > 5 and all(len(c) <= 200 for c in chunks)

def test_chunk_bad_settings():
    import pytest
    with pytest.raises(ValueError):
        chunk_text("abc", size=10, overlap=10)

def test_html_ingestion_keeps_metadata(tmp_path):
    d = tmp_path / "pests"; d.mkdir()
    (d / "sample.html").write_text("<html><body><script>x()</script><p>Sample synthetic text about paddy pests.</p></body></html>")
    chunks = list(build_chunks(tmp_path, 800, 100))
    assert chunks and chunks[0]["category"] == "pests"
    assert chunks[0]["source"] == "sample.html" and chunks[0]["page"] == 1 and chunks[0]["date"]
    assert "x()" not in chunks[0]["text"]

def test_html_table_rows_stay_together(tmp_path):
    d = tmp_path / "fertiliser"; d.mkdir()
    (d / "table.html").write_text(
        "<table><tr><th>Soil P</th><th>TSP kg</th></tr>"
        "<tr><td>Low</td><td>SYNTHETIC-10</td></tr></table>")
    text = " ".join(c["text"] for c in build_chunks(tmp_path, 800, 100))
    assert "Soil P | TSP kg" in text
    assert "Low | SYNTHETIC-10" in text


def test_html_website_clutter_removed(tmp_path):
    d = tmp_path / "fertiliser"; d.mkdir()
    (d / "page.html").write_text(
        "<p>Address : Bathalagoda</p><p>E- Mail : x@example.lk</p><p>Telephone : 123</p>"
        "<p>Fax : 456</p><p>Facebook</p><p>\u0dc3\u0dd2</p><p>\u0ba4</p>"
        "<p>Synthetic text about paddy fertiliser.</p>")
    text = " ".join(c["text"] for c in build_chunks(tmp_path, 800, 100))
    assert "Synthetic text about paddy fertiliser." in text
    for junk in ["Address", "E- Mail", "Telephone", "Fax", "Facebook", "\u0dc3\u0dd2", "\u0ba4"]:
        assert junk not in text


def test_pdf_table_rows_fill_merged_label_and_join_lines():
    rows = [["Soil K levels", "Week", "MOP kg/ha"],
            ["Low (SYNTHETIC)", "2", "0"],
            [None, "4", "25"],
            ["", "", ""],
            ["Bitter\ngourd", "6", "35"]]
    out = rows_to_text(rows).splitlines()
    assert out[0] == "Soil K levels | Week | MOP kg/ha"
    assert out[2] == "Low (SYNTHETIC) | 4 | 25"      # empty first cell repeats the label
    assert out[3] == "Bitter gourd | 6 | 35"         # line break inside a cell removed
    assert len(out) == 4                              # empty row skipped


def test_chunks_do_not_split_table_rows_or_words():
    import re
    rows = [f"Row{i} SYNTHETIC | {i} | {i * 2}" for i in range(100)]
    chunks = chunk_text("\n".join(rows), size=200, overlap=40)
    assert len(chunks) > 5 and all(len(c) <= 200 for c in chunks)
    for c in chunks:
        for line in c.splitlines():
            assert re.fullmatch(r"Row\d+ SYNTHETIC \| \d+ \| \d+", line), line   # every row complete