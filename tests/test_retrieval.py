from retrieval.fusion import reciprocal_rank_fusion
from retrieval.bm25 import BM25Index
from retrieval.hybrid import HybridRetriever

CHUNKS = [
    {"chunk_id": "a", "text": "urea fertiliser rate for irrigated paddy", "source": "s1", "page": 1, "category": "fertiliser"},
    {"chunk_id": "b", "text": "brown planthopper pest in paddy", "source": "s2", "page": 3, "category": "pest"},
    {"chunk_id": "c", "text": "rainfall forecast and weather", "source": "s3", "page": 2, "category": "weather"},
]

def test_rrf_prefers_items_ranked_high_in_both():
    assert reciprocal_rank_fusion([["a", "b", "c"], ["b", "a", "c"]])[:2] in (["a", "b"], ["b", "a"])
    assert reciprocal_rank_fusion([["x", "y"], ["x", "z"]])[0] == "x"

def test_bm25_and_category_filter():
    idx = BM25Index(CHUNKS)
    assert idx.search("fertiliser rate", 3)[0] == "a"
    assert idx.search("paddy", 3, category="pest") == ["b"]

def test_baseline_hybrid_runs_without_models():
    r = HybridRetriever(CHUNKS)          # BM25 only baseline
    assert r.search("planthopper", top_k=1)[0]["chunk_id"] == "b"
