from typing import Annotated, TypedDict
import operator
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    query: str
    steps: Annotated[list[str], operator.add]
    result: str


def validate_input(state: State) -> dict:
    return {"steps": ["validate_input"]}


def route_query(state: State) -> str:
    return "urgent" if "urgent" in state["query"].lower() else "normal"


def handle_urgent(state: State) -> dict:
    return {
        "steps": ["handle_urgent"],
        "result": f"FAST-TRACKED: {state['query']}",
    }


def handle_normal(state: State) -> dict:
    return {
        "steps": ["handle_normal"],
        "result": f"PROCESSED: {state['query']}",
    }


builder = StateGraph(State)
builder.add_node("validate", validate_input)
builder.add_node("urgent_node", handle_urgent)
builder.add_node("normal_node", handle_normal)

builder.add_edge(START, "validate")
builder.add_conditional_edges(
    "validate",
    route_query,
    {
        "urgent": "urgent_node",
        "normal": "normal_node",
    },
)
builder.add_edge("urgent_node", END)
builder.add_edge("normal_node", END)

app = builder.compile()

if __name__ == "__main__":
    for text in ["normal request", "URGENT: server down"]:
        output = app.invoke({"query": text, "steps": [], "result": ""})
        print(output)
