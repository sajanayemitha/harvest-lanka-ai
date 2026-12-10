# Coding steps (in order)

1. **Setup (everyone, Fernando leads):** venv, `pip install -r requirements.txt`, folders, `.env` from `.env.example`.
2. **Ingestion (Fernando, Yemitha):** `python -m ingestion.ingest`; test on a real fertiliser PDF early (tables!). Be ready to explain the chunk size/overlap.
3. **Hybrid retrieval (Yemitha, Fernando):** BM25 + FAISS + RRF + cross-encoder + category filter. `HybridRetriever(chunks)` with no models is your BM25 baseline for evaluation.
4. **Grounded answers (Pathiraja):** `answering/llm.py` - free Groq key in `.env`, refusal when evidence is missing, retry on rate limits. TODO: follow-up rewriting.
5. **Backend and UI (Sathsarani):** `backend/main.py`, `frontend/app.py`. Show answer, sources and tool calls. Checkpoint 1 demo (18 Dec) = steps 2-5.
6. **Knowledge graph (Sansitha, Sajith):** extend `knowledge_graph/`: build 150+ triples (partly from documents by code), SPARQL for the 5 competency questions.
7. **Tools (Sathsarani, Wathsala):** `agent/tools.py` (calculator, weather, officer request with confirmation).
8. **Agent (Wathsala, Pathiraja):** LangGraph in `agent/graph.py`, step limit, input checks, saved traces.
9. **Evaluation (Sajith, Sansitha):** 30+ cases from `evaluation/test_cases_template.csv`; one script for all metrics; baseline vs final; check 10+ answers by hand.
10. **Finish (everyone):** README, licences list, `.env.example`, `v1.0` tag, design document, backup video (due 2 Feb).

Rules: feature branches, pull requests reviewed by someone else, 3+ meaningful commits each in your own name, no keys in the repo.
