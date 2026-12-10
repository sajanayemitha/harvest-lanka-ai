from evaluation.metrics import recall_at_k, reciprocal_rank, latency_summary
from knowledge_graph.build_graph import load_graph, run_sparql, CLASSES_QUERY

def test_metrics():
    assert recall_at_k(["a", "b", "c"], ["b", "z"], k=2) == 0.5
    assert reciprocal_rank(["a", "b"], ["b"]) == 0.5
    assert latency_summary([1, 2, 3, 4, 100])["median"] == 3

def test_ontology_meets_minimums():
    g = load_graph()
    assert len(run_sparql(g, CLASSES_QUERY)) >= 8
    props = run_sparql(g, "PREFIX owl: <http://www.w3.org/2002/07/owl#> SELECT ?p WHERE { ?p a owl:ObjectProperty }")
    assert len(props) >= 6
