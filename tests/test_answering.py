"""Answer-layer tests with a fake LLM and a fake retriever (no Groq key, no models)."""
from answering import llm

PASSAGE = {"chunk_id": "c1", "source": "rrdi_fert_rainfed_izdz.html", "page": 1,
           "text": "SYNTHETIC passage text."}

class FakeRetriever:
    def search(self, query, top_k=5, category=None):
        return [PASSAGE]

def test_prompt_labels_passages_with_source_and_page():
    prompt = llm.build_prompt("q", [PASSAGE])
    assert "[rrdi_fert_rainfed_izdz.html, p.1]" in prompt

def test_cited_answer_keeps_sources(monkeypatch):
    monkeypatch.setattr(llm, "call_llm", lambda m: "SYNTHETIC answer [rrdi_fert_rainfed_izdz.html, p.1]")
    out = llm.answer("q", FakeRetriever())
    assert out["sources"][0]["source"] == "rrdi_fert_rainfed_izdz.html"

def test_refusal_has_no_sources(monkeypatch):
    monkeypatch.setattr(llm, "call_llm", lambda m: "I could not find this in the documents.")
    out = llm.answer("q", FakeRetriever())
    assert out == {"answer": llm.REFUSAL, "sources": []}