"""Generates knowledge_graph/ontology.ttl from the classes/relations in the charter."""
CLASSES = ["PaddyCrop","PaddyVariety","CultivationStage","Fertiliser","FertiliserRecommendation","Field",
           "CultivationCondition","Pest","Disease","Symptom","ManagementPractice","WeatherCondition",
           "Location","AgriculturalSource"]
RELATIONS = ["hasVariety","hasCultivationStage","hasCondition","hasFertiliserRecommendation","appliesToStage",
             "appliesToField","hasSymptom","mayIndicate","managedBy","affectsCultivation","appliesToLocation","supportedBy"]
out = ["@prefix hl: <http://example.org/harvestlanka#> .",
       "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
       "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .", ""]
out += [f"hl:{c} a owl:Class ; rdfs:label \"{c}\" ." for c in CLASSES]
out += [""] + [f"hl:{r} a owl:ObjectProperty ; rdfs:label \"{r}\" ." for r in RELATIONS]
open("knowledge_graph/ontology.ttl", "w").write("\n".join(out) + "\n")
print("wrote knowledge_graph/ontology.ttl")
