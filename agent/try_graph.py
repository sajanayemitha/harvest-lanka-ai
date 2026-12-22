"""A tiny 2-node graph, to understand state, nodes and edges before building the real agent."""
from typing import TypedDict

from langgraph.graph import START, END, StateGraph


# The state is what travels through the graph. Every node sees it.
class State(TypedDict):
    question: str
    step_count: int
    trace: list[str]


# A node is a function. It returns only the parts of the state it wants to change.
def understand(state: State) -> dict:
    return {
        "step_count": state["step_count"] + 1,
        "trace": state["trace"] + [f"understood: {state['question']}"],
    }


def respond(state: State) -> dict:
    return {
        "step_count": state["step_count"] + 1,
        "trace": state["trace"] + ["wrote an answer"],
    }


builder = StateGraph(State)

# Register each node under a name.
builder.add_node("understand", understand)
builder.add_node("respond", respond)

# Edges set the order: start -> understand -> respond -> end.
builder.add_edge(START, "understand")
builder.add_edge("understand", "respond")
builder.add_edge("respond", END)

graph = builder.compile()


if __name__ == "__main__":
    result = graph.invoke(
        {"question": "What causes hopper burn in paddy?", "step_count": 0, "trace": []}
    )
    for key, value in result.items():
        print(f"{key}: {value}")
