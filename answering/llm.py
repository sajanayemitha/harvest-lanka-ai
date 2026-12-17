"""Grounded answers. The LLM may only use retrieved passages and must cite them."""
import time, requests
import config

REFUSAL = "I could not find this in the documents."

SYSTEM = (
    "You are Harvest Lanka AI, an assistant for paddy farmers in Polonnaruwa, Sri Lanka. "
    "Answer ONLY from the passages provided. Cite every claim by copying the label shown above "
    "its passage, for example [rrdi_fert_rainfed_izdz.html, p.1]. Never cite a passage number. "
    "If the passages do not support an answer, reply exactly: " + REFUSAL + " "
    "Never invent a dose, quantity or chemical recommendation. For pest, disease or chemical "
    "questions, always advise confirming with an agricultural officer. Keep answers short and plain."
)

def build_prompt(question, passages):
    ctx = "\n\n".join(f"[{p['source']}, p.{p['page']}]\n{p['text']}" for p in passages)
    return f"Passages:\n{ctx}\n\nQuestion: {question}"

def call_llm(messages, retries=4):
    for attempt in range(retries):
        if config.LLM_PROVIDER == "ollama":
            r = requests.post("http://localhost:11434/api/chat",
                              json={"model": config.OLLAMA_MODEL, "messages": messages, "stream": False}, timeout=120)
        else:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                              headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
                              json={"model": config.GROQ_MODEL, "messages": messages, "temperature": 0}, timeout=60)
        if r.status_code == 429:                      # rate limit: wait and retry
            time.sleep(2 ** attempt * 5); continue
        r.raise_for_status()
        data = r.json()
        return data["message"]["content"] if config.LLM_PROVIDER == "ollama" else data["choices"][0]["message"]["content"]
    raise RuntimeError("LLM rate limit: gave up after retries")

def rewrite_followup(question, history):
    """TODO (R4): use chat history to turn a follow-up into a standalone question."""
    return question

def answer(question, retriever, history=None, category=None):
    q = rewrite_followup(question, history or [])
    passages = retriever.search(q, top_k=5, category=category)
    if not passages:
        return {"answer": REFUSAL, "sources": []}
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": build_prompt(q, passages)}]
    reply = call_llm(messages).strip()
    if REFUSAL.rstrip(".").lower() in reply.lower():   # the model refused: no sources to show
        return {"answer": REFUSAL, "sources": []}
    return {"answer": reply,
            "sources": [{"source": p["source"], "page": p["page"], "chunk_id": p["chunk_id"]} for p in passages]}
