"""The LangGraph agent for Harvest Lanka AI.

Flow: decide -> run_tool -> decide -> ... -> finish
  * decide   : the LLM returns {"tool": "...", "args": {...}} or {"tool": "finish"}
  * run_tool : the chosen tool runs, after its arguments are checked
  * finish   : writes a JSON trace of the whole run to traces/

Safeguards: MAX_STEPS, validated arguments, and no officer request is saved
without the user confirming it outside the graph.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Optional, TypedDict

from langgraph.graph import START, END, StateGraph

from agent import tools

MAX_STEPS = 6
TRACE_DIR = Path("traces")


class ToolArgumentError(ValueError):
    """Raised when the arguments the LLM asked for do not make sense."""


# ---------------------------------------------------------------- state

class AgentState(TypedDict):
    question: str
    chat_history: list
    step_count: int
    tool_results: list
    trace: list
    next_tool: str
    next_args: dict
    pending_confirmation: Optional[dict]


# ------------------------------------------------------ argument checks

def _require_text(args: dict, key: str) -> str:
    value = args.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ToolArgumentError(f"{key} must be a non-empty string")
    return value.strip()


def _require_number(args: dict, key: str) -> float:
    value = args.get(key)
    # bool is a subclass of int in Python, so reject it on purpose.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ToolArgumentError(f"{key} must be a number")
    return float(value)


# ------------------------------------------------------------- the tools

_retriever = None


def _get_retriever():
    """Built once, on first use, because it loads models."""
    global _retriever
    if _retriever is None:
        from retrieval.hybrid import HybridRetriever
        _retriever = HybridRetriever.from_files()
    return _retriever


def run_document_search(args: dict) -> dict:
    query = _require_text(args, "query")
    category = args.get("category")
    if category is not None and not isinstance(category, str):
        raise ToolArgumentError("category must be a string when given")
    try:
        passages = _get_retriever().search(query, top_k=5, category=category)
    except Exception as error:
        return {"tool": "document_search", "error": str(error), "passages": []}
    return {"tool": "document_search", "query": query, "category": category,
            "passages": [{"source": p["source"], "page": p["page"],
                          "chunk_id": p["chunk_id"], "text": p["text"]} for p in passages]}


def run_knowledge_graph_query(args: dict) -> dict:
    """Stub until the knowledge graph is built. Returns no rows, never invented facts."""
    question = _require_text(args, "question")
    return {"tool": "knowledge_graph_query", "question": question, "rows": [],
            "note": "knowledge graph not built yet"}


def run_weather(args: dict) -> dict:
    days = args.get("days", 7)
    if isinstance(days, bool) or not isinstance(days, int) or not 1 <= days <= 16:
        raise ToolArgumentError("days must be a whole number between 1 and 16")
    try:
        daily = tools.weather_tool(days=days)
    except Exception as error:
        # A failed forecast must not kill the run.
        return {"tool": "weather", "error": str(error)}
    return {"tool": "weather", "days": days, "daily": daily}


def run_fertiliser_calculator(args: dict) -> dict:
    """The rate must come from a cited document. This only scales it to the field."""
    rate = _require_number(args, "rate_kg_per_acre")
    field_size = _require_number(args, "field_size")
    unit = args.get("unit", "acres")
    if not isinstance(unit, str):
        raise ToolArgumentError("unit must be a string")
    try:
        result = tools.fertiliser_calculator(rate, field_size, unit)
    except ValueError as error:
        raise ToolArgumentError(str(error)) from error
    return {"tool": "fertiliser_calculator", "rate_kg_per_acre": rate, **result}


def run_officer_request(args: dict) -> dict:
    """Draft only. save_officer_request is never called from inside the graph."""
    summary = _require_text(args, "summary")
    details = _require_text(args, "details")
    return {"tool": "officer_request",
            "draft": tools.prepare_officer_request(summary, details)}


TOOLS: dict = {
    "document_search": run_document_search,
    "knowledge_graph_query": run_knowledge_graph_query,
    "weather": run_weather,
    "fertiliser_calculator": run_fertiliser_calculator,
    "officer_request": run_officer_request,
}


# ------------------------------------------------------------ the nodes

SYSTEM = (
    "You pick one tool for a paddy farming question. Reply with JSON only, "
    'like {"tool": "document_search", "args": {"query": "..."}}. '
    "Tools: document_search(query, category), knowledge_graph_query(question), "
    "weather(days), fertiliser_calculator(rate_kg_per_acre, field_size, unit), "
    "officer_request(summary, details). "
    'When you have enough, reply {"tool": "finish", "args": {}}. '
    "Never invent a fertiliser rate: it must come from document_search first."
)


def _parse_choice(raw: str) -> dict:
    """Take the JSON object out of the reply, even if there is text around it."""
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object in the reply")
    choice = json.loads(raw[start:end + 1])
    if not isinstance(choice, dict) or "tool" not in choice:
        raise ValueError("the JSON has no tool key")
    args = choice.get("args", {})
    return {"tool": str(choice["tool"]), "args": args if isinstance(args, dict) else {}}


def _default_llm(messages: list) -> str:
    from answering.llm import call_llm
    return call_llm(messages)


def make_decide(llm: Callable[[list], str]):
    """Returns the decide node. llm is swapped for a fake one in the tests."""
    def decide(state: AgentState) -> dict:
        messages = [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": json.dumps({
                "question": state["question"],
                "results_so_far": [r.get("tool") for r in state["tool_results"]],
            })},
        ]
        try:
            choice = _parse_choice(llm(messages))
        except Exception as error:
            # An unreadable reply ends the run instead of looping.
            return {"step_count": state["step_count"] + 1,
                    "next_tool": "finish", "next_args": {},
                    "trace": state["trace"] + [{"step": "decide", "error": str(error)}]}
        return {"step_count": state["step_count"] + 1,
                "next_tool": choice["tool"], "next_args": choice["args"],
                "trace": state["trace"] + [{"step": "decide", "tool": choice["tool"],
                                            "args": choice["args"]}]}
    return decide


def route(state: AgentState) -> str:
    """The step limit wins over whatever the LLM asked for."""
    if state["step_count"] >= MAX_STEPS:
        return "finish"
    if state["next_tool"] not in TOOLS:
        return "finish"
    return "run_tool"


def run_tool(state: AgentState) -> dict:
    name, args = state["next_tool"], state["next_args"]
    try:
        result = TOOLS[name](args)
    except ToolArgumentError as error:
        result = {"tool": name, "error": f"bad arguments: {error}"}
    update = {"step_count": state["step_count"] + 1,
              "tool_results": state["tool_results"] + [result],
              "trace": state["trace"] + [{"step": "run_tool", "tool": name,
                                          "error": result.get("error")}]}
    if name == "officer_request" and "draft" in result:
        update["pending_confirmation"] = result["draft"]
    return update


def finish(state: AgentState) -> dict:
    """Writes the trace. traces/ is in .gitignore, so it is made at runtime."""
    TRACE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    record = {"question": state["question"], "steps": state["step_count"],
              "trace": state["trace"], "tool_results": state["tool_results"],
              "pending_confirmation": state["pending_confirmation"]}
    (TRACE_DIR / f"run-{stamp}.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"trace": state["trace"] + [{"step": "finish", "file": f"run-{stamp}.json"}]}


# ------------------------------------------------------------ the graph

def build_graph(llm: Callable[[list], str] = _default_llm):
    builder = StateGraph(AgentState)
    builder.add_node("decide", make_decide(llm))
    builder.add_node("run_tool", run_tool)
    builder.add_node("finish", finish)

    builder.add_edge(START, "decide")
    builder.add_conditional_edges("decide", route,
                                  {"run_tool": "run_tool", "finish": "finish"})
    builder.add_edge("run_tool", "decide")   # the loop
    builder.add_edge("finish", END)
    return builder.compile()


def run_agent(question: str, llm: Callable[[list], str] = _default_llm,
              chat_history: Optional[list] = None) -> dict:
    return build_graph(llm).invoke({
        "question": question, "chat_history": chat_history or [],
        "step_count": 0, "tool_results": [], "trace": [],
        "next_tool": "", "next_args": {}, "pending_confirmation": None,
    })


def confirm_officer_request(draft: dict, approved: bool) -> dict:
    """Called by the interface after the user clicks Confirm or Cancel.
    This is the only path to the database, and it is outside the graph."""
    return tools.save_officer_request(draft, confirmed=approved)
