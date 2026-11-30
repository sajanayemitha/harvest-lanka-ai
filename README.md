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

The repository currently contains project documentation. Implementation, source collection, retrieval, knowledge graph development, agent workflows, and evaluation will be added incrementally.

## 8. Contributors

_Add group member names and GitHub usernames here._

## 9. Disclaimer

This is an academic group project under development. Agricultural recommendations should be checked against current official guidance and the farmer's local conditions before being applied.
