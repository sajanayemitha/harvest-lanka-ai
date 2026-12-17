"""Demo step 2: BM25 results, vector results, and the combined hybrid top 5."""
import sys
from retrieval.hybrid import HybridRetriever

QUESTIONS = [
    "fertiliser recommendation for rainfed paddy in the dry zone",
    "how much urea for rainfed paddy",
    "when to apply top dressing for rainfed rice",
]

def show(title, chunks):
    print(f"  --- {title}")
    for rank, c in enumerate(chunks, start=1):
        snippet = c["text"][:90].replace("\n", " ")
        print(f"  {rank}. {c['source']} p.{c['page']} [{c['category']}] {snippet}")

if __name__ == "__main__":
    questions = [" ".join(sys.argv[1:])] if len(sys.argv) > 1 else QUESTIONS
    r = HybridRetriever.from_files()
    print("Chunks:", len(r.chunks))
    for q in questions:
        print("\nQ:", q)
        show("BM25 (keywords)", [r.by_id[i] for i in r.bm25.search(q, 5)])
        show("Vector (meaning)", [r.by_id[i] for i in r.vector.search(q, 5)])
        show("Hybrid: RRF + rerank", r.search(q, top_k=5))