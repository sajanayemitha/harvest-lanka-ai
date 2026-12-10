"""FastAPI backend. Run: uvicorn backend.main:app --reload   (then http://localhost:8000/docs)"""
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Harvest Lanka AI")
_retriever = None

class Ask(BaseModel):
    question: str
    category: Optional[str] = None

def get_retriever():
    global _retriever
    if _retriever is None:
        from retrieval.hybrid import HybridRetriever
        _retriever = HybridRetriever.from_files()
    return _retriever

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask")
def ask(body: Ask):
    from answering.llm import answer
    return answer(body.question, get_retriever(), category=body.category)
