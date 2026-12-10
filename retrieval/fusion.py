def reciprocal_rank_fusion(rankings, k=60):
    """rankings: list of ranked id lists. Returns ids sorted by fused score.
    score(id) = sum over lists of 1 / (k + rank), rank starting at 1."""
    scores = {}
    for ranking in rankings:
        for rank, cid in enumerate(ranking, start=1):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)
