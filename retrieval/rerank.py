"""Cross-encoder reranker (downloads the model on first use)."""
import config

class Reranker:
    def __init__(self, model_name=config.RERANK_MODEL):
        from sentence_transformers import CrossEncoder
        self.model = CrossEncoder(model_name)

    def rerank(self, query, chunks, top_k=5):
        if not chunks:
            return []
        scores = self.model.predict([(query, c["text"]) for c in chunks])
        ranked = sorted(zip(chunks, scores), key=lambda x: x[1], reverse=True)[:top_k]
        return [dict(c, rerank_score=float(s)) for c, s in ranked]
