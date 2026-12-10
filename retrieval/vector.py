"""Dense search with Sentence Transformers + FAISS (downloads the model on first use)."""
import json
from pathlib import Path
import numpy as np
import config

class VectorIndex:
    def __init__(self, chunks, model_name=config.EMBEDDING_MODEL, index=None):
        from sentence_transformers import SentenceTransformer
        self.chunks, self.model = chunks, SentenceTransformer(model_name)
        self.index = index if index is not None else self._build()

    def _embed(self, texts):
        return np.asarray(self.model.encode(texts, normalize_embeddings=True,
                                            show_progress_bar=False), dtype="float32")

    def _build(self):
        import faiss
        emb = self._embed([c["text"] for c in self.chunks])
        index = faiss.IndexFlatIP(emb.shape[1])
        index.add(emb)
        return index

    def search(self, query, k=20, category=None):
        n = min(len(self.chunks), k * 5 if category else k)
        _, idx = self.index.search(self._embed([query]), n)
        out = []
        for i in idx[0]:
            if i < 0: continue
            if category and self.chunks[i].get("category") != category: continue
            out.append(self.chunks[i]["chunk_id"])
            if len(out) >= k: break
        return out

    def save(self, directory=config.INDEX_DIR):
        import faiss
        Path(directory).mkdir(parents=True, exist_ok=True)
        faiss.write_index(self.index, str(Path(directory) / "faiss.index"))
