"""A 3-node loop: decide -> run a tool -> decide again, with a step limit.

The decide node is a fake LLM for now: it picks a tool from keywords.
Later the real LLM returns JSON like {"tool": "...", "args": {...}}.
"""
from typing import TypedDict

from langgraph.graph import START, END, StateGraph

MAX_STEPS = 4


class State(TypedDict):
    question: str
    step_count: int
    tool_results: list[str]
    trace: list[str]
    next_tool: str


def decide(state: State) -> dict:
    """Stand-in for the LLM: choose a tool, or finish if a tool already ran."""
    question = state["question"].lower()

    if state["tool_results"]:
        choice = "finish"
    elif "weather" in question or "rain" in question:
        choice = "weather"
    else:
        choice = "doc_search"

    return {
        "step_count": state["step_count"] + 1,
        "next_tool": choice,
        "trace": state["trace"] + [f"decided: {choice}"],
    }


def route(state: State) -> str:
    """Decide which node runs next. The step limit wins over the tool choice."""
    if state["step_count"] >= MAX_STEPS:
        return "finish"
    return state["next_tool"]


def weather(state: State) -> dict:
    """Placeholder. The real tool is Open-Meteo in agent/tools.py."""
    return {
        "step_count": state["step_count"] + 1,
        "tool_results": state["tool_results"] + ["weather: placeholder result"],
        "trace": state["trace"] + ["ran weather"],
    }


def doc_search(state: State) -> dict:
    """Placeholder. The real tool is the hybrid retriever."""
    return {
        "step_count": state["step_count"] + 1,
        "tool_results": state["tool_results"] + ["doc_search: placeholder result"],
        "trace": state["trace"] + ["ran doc_search"],
    }


builder = StateGraph(State)
builder.add_node("decide", decide)
builder.add_node("weather", weather)
builder.add_node("doc_search", doc_search)

builder.add_edge(START, "decide")

# A conditional edge: route() returns a key, the map says which node that key means.
builder.add_conditional_edges(
    "decide",
    route,
    {"weather": "weather", "doc_search": "doc_search", "finish": END},
)

# After a tool runs, go back to decide. This is the loop.
builder.add_edge("weather", "decide")
builder.add_edge("doc_search", "decide")

graph = builder.compile()


if __name__ == "__main__":
    questions = [
        "Will it rain in Polonnaruwa this week?",
        "What are the symptoms of brown planthopper?",
    ]
    for question in questions:
        result = graph.invoke(
            {
                "question": question,
                "step_count": 0,
                "tool_results": [],
                "trace": [],
                "next_tool": "",
            }
        )
        print(f"\nQ: {question}")
        print(f"   steps: {result['step_count']}")
        print(f"   trace: {result['trace']}")
        print(f"   results: {result['tool_results']}")
