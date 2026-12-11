from typing import TypedDict
from langgraph.graph import StateGraph, START, END


# state
class State(TypedDict):
    input_text: str
    processed_steps: list[str]


# nodes
def step_one(state: State) -> dict:
    print("---Executing Step One---")
    new_steps = state["processed_steps"] + ["step_one"]
    return {"processed_steps": new_steps}


def step_two(state: State) -> dict:
    print("---Executing Step Two---")
    new_steps = state["processed_steps"] + ["step_two"]
    return {"processed_steps": new_steps}


# build the graph
builder = StateGraph(State)

# add our nodes to graph
builder.add_node("step_one", step_one)
builder.add_node("step_two", step_two)

# connect nodes with edges
builder.add_edge(START, "step_one")
builder.add_edge("step_one", "step_two")
builder.add_edge("step_two", END)

# compile the graph into an executable runnable
app = builder.compile()

# run the graph with an initial state
initial_state = {"input_text": "Hello world", "processed_steps": []}
result = app.invoke(initial_state)
print("Final Result:", result)

print("\nStreaming events:")
for event in app.stream(initial_state):
    print(event)