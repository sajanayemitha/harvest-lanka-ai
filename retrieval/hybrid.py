"""Hybrid retrieval: BM25 + vector -> RRF -> cross-encoder rerank, with a category filter.
Pass vector=None / reranker=None to run a simpler baseline (useful for evaluation)."""
import json
from pathlib import Path
import config
from retrieval.bm25 import BM25Index
from retrieval.fusion import reciprocal_rank_fusion

def load_chunks(path=config.CHUNKS_PATH):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

class HybridRetriever:
    def __init__(self, chunks, vector=None, reranker=None):
        self.chunks = chunks
        self.by_id = {c["chunk_id"]: c for c in chunks}
        self.bm25 = BM25Index(chunks)
        self.vector, self.reranker = vector, reranker

    @classmethod
    def from_files(cls, use_vector=True, use_reranker=True):
        chunks = load_chunks()
        vector = reranker = None
        if use_vector:
            from retrieval.vector import VectorIndex
            vector = VectorIndex.load(chunks)      # fast: read the saved index
            if vector is None:                     # none saved, or chunks changed
                vector = VectorIndex(chunks)       # slow: embed every chunk
                vector.save()
        if use_reranker:
            from retrieval.rerank import Reranker
            reranker = Reranker()
        return cls(chunks, vector, reranker)

    def search(self, query, top_k=5, candidates=20, category=None):
        rankings = [self.bm25.search(query, candidates, category)]
        if self.vector:
            rankings.append(self.vector.search(query, candidates, category))
        fused = reciprocal_rank_fusion(rankings)[:candidates]
        docs = [self.by_id[i] for i in fused]
        if self.reranker:
            return self.reranker.rerank(query, docs, top_k)
        return docs[:top_k]