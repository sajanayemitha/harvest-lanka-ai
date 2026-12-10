"""Step 6 - TODO: build triples from documents by code (plus curated facts) and save graph.ttl.
Target: >=150 triples, queried with SPARQL by the agent. Helpers below load the ontology and run SPARQL."""
from pathlib import Path
from rdflib import Graph

ONTOLOGY = Path(__file__).parent / "ontology.ttl"

def load_graph():
    g = Graph(); g.parse(ONTOLOGY, format="turtle"); return g

def run_sparql(g, query):
    return [tuple(str(x) for x in row) for row in g.query(query)]

CLASSES_QUERY = """PREFIX owl: <http://www.w3.org/2002/07/owl#>
SELECT ?c WHERE { ?c a owl:Class }"""
