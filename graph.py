# Connects the three agents with LangGraph.
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

import db
from agents import calling_agent, decision_agent, detail_agent
from phone import transcript


class State(TypedDict, total=False):
    queue: list      # visit ids still to call
    visit: dict      # the visit we are calling about
    result: str      # confirm, reschedule, confirmed, cancelled or human
    reason: str      # one line: why
    details: dict    # problem and landmark
    callback: str    # a question a human must answer later


def human_handoff(state):
    print("  >> SENT TO HUMAN:", state["reason"])
    return {}


def save(state):
    visit, details = state["visit"], state["details"]
    # PostgreSQL: the result
    db.sql.execute("UPDATE visits SET status = %s, reason = %s, problem = %s, landmark = %s WHERE id = %s",
                   [state["result"], state["reason"], details.get("problem"), details.get("landmark"), visit["id"]])
    # MongoDB: the full story of the call
    db.mongo.calls.insert_one({
        "visit_id": visit["id"], "customer": visit["name"], "transcript": list(transcript),
        "details": details, "decision": state["result"], "reason": state["reason"],
        "callback": state["callback"],
        "sent_to_human": state["result"] == "human" or state["callback"] is not None})
    print(f"  => {state['result']}: {state['reason']}")
    return {}


# Routing: which node comes next?
def after_calling(state):
    if state["result"] == "human":
        return "human_handoff"
    if state["result"] == "cancelled":
        return "save"
    return "detail_agent"


def after_detail(state):
    return "human_handoff" if state["result"] == "human" else "save"


def after_save(state):
    return "calling_agent" if state["queue"] else "decision_agent"


builder = StateGraph(State)
builder.add_node("calling_agent", calling_agent)
builder.add_node("detail_agent", detail_agent)
builder.add_node("human_handoff", human_handoff)
builder.add_node("save", save)
builder.add_node("decision_agent", decision_agent)

builder.add_edge(START, "calling_agent")
builder.add_conditional_edges("calling_agent", after_calling, ["detail_agent", "human_handoff", "save"])
builder.add_conditional_edges("detail_agent", after_detail, ["human_handoff", "save"])
builder.add_edge("human_handoff", "save")
builder.add_conditional_edges("save", after_save, ["calling_agent", "decision_agent"])
builder.add_edge("decision_agent", END)
graph = builder.compile()


def run(visit_ids, name):
    graph.invoke({"queue": visit_ids}, {"recursion_limit": 100, "run_name": name})
