"""Retrieval metrics. Ranked ids vs the set of relevant ids per question."""
import statistics

def recall_at_k(ranked, relevant, k=5):
    return len(set(ranked[:k]) & set(relevant)) / len(relevant) if relevant else 0.0

def reciprocal_rank(ranked, relevant):
    for i, cid in enumerate(ranked, start=1):
        if cid in relevant:
            return 1.0 / i
    return 0.0

def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0

def latency_summary(seconds):
    s = sorted(seconds)
    p95 = s[min(len(s) - 1, int(round(0.95 * (len(s) - 1))))]
    return {"median": statistics.median(s), "p95": p95}
