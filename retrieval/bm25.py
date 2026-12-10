import re
from rank_bm25 import BM25Okapi

def tokenize(text: str):
    return re.findall(r"\w+", text.lower())

class BM25Index:
    def __init__(self, chunks):
        self.chunks = chunks
        self.bm25 = BM25Okapi([tokenize(c["text"]) for c in chunks])

    def search(self, query, k=20, category=None):
        scores = self.bm25.get_scores(tokenize(query))
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        out = []
        for i in order:
            if category and self.chunks[i].get("category") != category:
                continue
            if scores[i] <= 0:
                break
            out.append(self.chunks[i]["chunk_id"])
            if len(out) >= k:
                break
        return out
