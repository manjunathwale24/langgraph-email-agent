from typing import TypedDict
from langgraph.graph import StateGraph, START, END


# 1. Define the State
class State(TypedDict):
    message: str


# 2. Define Nodes
def node_a(state: State) -> dict:
    return {"message": state["message"] + " -> node_a"}


def node_b(state: State) -> dict:
    return {"message": state["message"] + " -> node_b"}


# 3. Build the Graph
builder = StateGraph(State)
builder.add_node("node_a", node_a)
builder.add_node("node_b", node_b)

# 4. Connect Edges
builder.add_edge(START, "node_a")
builder.add_edge("node_a", "node_b")
builder.add_edge("node_b", END)

# 5. Compile & Run
graph = builder.compile()

if __name__ == "__main__":
    result = graph.invoke({"message": "start"})
    print(result)
