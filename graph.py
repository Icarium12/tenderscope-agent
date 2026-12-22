from datetime import date
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from extract import Tender, extract_tender, SAMPLE

class State(TypedDict):
    text: str
    tender: Tender | None
    problems: list[str]
    attempts: int
    status: str

def extract(state: State):
    text = state["text"]
    if state["problems"]:
        text+=f"\n\nNote: a first pass found: {state['problems']}. Check the text again, but do not guess."
    return {"tender": extract_tender(text), "attempts": state["attempts"] + 1}

def check(state: State):
    t = state["tender"]
    problems = []
    if t.deadline is None:
        problems.append("no deadline")
    elif t.deadline < date.today():
        problems.append("deadline has passed")
    if not t.requirements:
        problems.append("no requirements")
    return {"problems": problems}

def route(state: State):
    if not state["problems"]:
        return "ready"
    if state["attempts"] < 2:
        return "extract"
    return "review"

def ready(state: State):
    return {"status": "ready"}

def review(state: State):
    return {"status": "needs_review"}

builder = StateGraph(State)
builder.add_node("extract", extract)
builder.add_node("check", check)
builder.add_node("ready", ready)
builder.add_node("review", review)

builder.add_edge(START, "extract")
builder.add_edge("extract", "check")
builder.add_conditional_edges("check", route, ["ready", "extract", "review"])
builder.add_edge("ready", END)
builder.add_edge("review", END)

graph = builder.compile()

if __name__ == "__main__":
    result = graph.invoke(
        {"text": SAMPLE, "tender": None, "problems": [], "attempts":0, "status": ""}
    )
    print(result["status"], result["attempts"], result["problems"])
