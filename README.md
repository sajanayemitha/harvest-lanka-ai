# Harvest Lanka AI

An AI-powered paddy farming assistant designed to support farmers in **Polonnaruwa District, Sri Lanka**.

> **Project status:** In development. The features and architecture below describe the planned system, not completed functionality.

## 1. Project Overview

Paddy farmers need reliable, locally relevant information about cultivation practices, fertiliser application, weather conditions, and pest and disease management. This project aims to bring information from trusted agricultural sources into one assistant that can provide evidence-based answers with source citations.

The initial scope focuses on paddy cultivation in the dry zone of Sri Lanka, with particular attention to Polonnaruwa District. Recommendations will distinguish between irrigated and rainfed cultivation wherever official guidance differs.

## 2. Planned Features

- **Agricultural question answering:** Answer questions using retrieved information from trusted agricultural documents and provide supporting citations.
- **Fertiliser guidance:** Retrieve relevant recommendations based on cultivation conditions and growth stage.
- **Field-size calculator:** Estimate fertiliser quantities using the selected recommendation and the farmer's field size.
- **Cultivation guidance:** Explain paddy cultivation stages, practices, and relevant varieties.
- **Weather-aware information:** Use weather data to provide context for farming decisions.
- **Pest and disease information:** Provide source-grounded information and recommend consulting an agricultural officer when evidence is insufficient.
- **Field-officer request workflow:** Prepare a request for assistance, with user confirmation before submission.

## 3. Planned Technical Approach

The system is expected to combine:

1. **Document ingestion** to collect, extract, clean, and index agricultural information from multiple public sources and document formats.
2. **Hybrid retrieval** using BM25 keyword search and vector search, followed by Reciprocal Rank Fusion (RRF) and reranking.
3. **Knowledge graph** to represent agricultural concepts and their relationships, queried when structured relationships are useful.
4. **Agentic workflow** to select suitable tools, retrieve evidence, perform calculations, and request user confirmation before actions.
5. **Application layer** with an API backend and a user interface.

### Proposed technology stack

The final selection will use free and open-source tools where possible.

- **Language:** Python
- **Retrieval:** BM25, Sentence Transformers, vector index, and a cross-encoder reranker
- **Knowledge graph:** RDFLib and SPARQL
- **Agent orchestration:** LangGraph
- **Backend:** FastAPI
- **Frontend:** Streamlit
- **Local storage:** SQLite
- **Version control:** Git and GitHub

## 4. Initial Information Sources

The project will investigate relevant public information from sources such as:

- [Department of Agriculture, Sri Lanka](https://doa.gov.lk/)
- [Department of Meteorology, Sri Lanka](https://meteo.gov.lk/)
- [Food and Agriculture Organization (FAO)](https://www.fao.org/)
- [Open-Meteo](https://open-meteo.com/) for weather data

The exact documents and datasets used will be recorded during data collection. Source relevance, access conditions, and licensing will be checked before inclusion.

## 5. Intended Users and Scope

- **Primary users:** Paddy farmers in Polonnaruwa District.
- **Secondary users:** Agricultural officers and people assisting farmers.
- **Initial crop:** Paddy.
- **Initial geographical focus:** Polonnaruwa District, Sri Lanka.
- **Initial language:** English. Sinhala support may be considered as a future enhancement.

## 6. Responsible Use

The assistant is intended to support access to agricultural information, not replace professional agricultural advice. Answers should be grounded in retrieved sources. If reliable evidence is unavailable or a case requires field inspection, the assistant should say so and direct the user to an appropriate agricultural officer. Any external action must require user confirmation.

## 7. Project Status

Under development. The repository now contains a starter skeleton; everything listed above is still a planned feature unless the table below says otherwise.

| Part | State |
|---|---|
| Ingestion (PDF/HTML, chunks with source/page/date/category) | runs on all sources in data/sources.csv (5 categories); title in every chunk |
| BM25, RRF, category filter | starter code with tests |
| Vector search, cross-encoder, LLM answers | run end to end on localhost with Groq; FAISS index saved and reloaded; answers cite [file, p.page]; refusal checked by hand on one question |
| Fertiliser calculator, officer request (confirmation required), weather tool | starter code; calculator and request tested, weather not run |
| Knowledge graph | ontology generated; triples not built |
| LangGraph agent, evaluation set and scripts | not started |

### Setup
```bash
python -m venv .venv
.venv\Scripts\activate        # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
cp .env.example .env          # add your own free Groq key; never commit .env
```

### Run (as each part is completed)
```bash
python -m ingestion.fetch         # download every source in data/sources.csv -> data/raw/<category>/
python -m ingestion.ingest        # data/raw/<category>/* -> data/processed/chunks.jsonl
python -m retrieval.try_search    # BM25, vector and hybrid results; first run builds the FAISS index (a few minutes)
python -m pytest                  # tests that need no model downloads or Groq key
uvicorn backend.main:app --reload # terminal 1: backend at http://localhost:8000/docs
streamlit run frontend/app.py     # terminal 2: interface at http://localhost:8501
```

### Folder structure
`ingestion/` · `retrieval/` · `answering/` · `knowledge_graph/` · `agent/` · `backend/` · `frontend/` · `evaluation/` · `tests/` · `docs/`

### Licences
To be listed for each main library and data source before hand-in.

## 8. Contributors

| Name | GitHub |
|---|---|
| P.U.O. Fernando (group leader) | UchithaFernando |
| M.R.S. Yemitha | sajanayemitha |
| P.W.A.I. Pathiraja | AnushkaIshan6040 |
| K.A.S. Sansitha | Sandaru37 |
| L.H. Wathsala | hiruniwathsala88-source |
| U.A.A.D. Sathsarani | dinithi-sathsarani |
| M.F.M. Sajith | mohommedsaajith |

## 9. Disclaimer

This is an academic group project under development. Agricultural recommendations should be checked against current official guidance and the farmer's local conditions before being applied.
