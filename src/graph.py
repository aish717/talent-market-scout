from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.store.memory import InMemoryStore
from langgraph.types import Send

from src.state import MarketScoutState
from src.nodes import (
    intake_node,
    check_clarity_node,
    plan_search_node,
    approve_plan_node,
    fetch_postings_node,
    split_batches_node,
    analyze_batch_node,
    write_brief_node
)

def route_clarity(state: MarketScoutState) -> Literal["plan_search", "check_clarity"]:
    return "plan_search" if state.get("is_clear", False) else "check_clarity"

def route_plan_approval(state: MarketScoutState) -> Literal["fetch_postings", "plan_search"]:
    return "fetch_postings" if state.get("plan_approved", True) else "plan_search"

def build_graph():
    builder = StateGraph(MarketScoutState)

    builder.add_node("intake", intake_node)
    builder.add_node("check_clarity", check_clarity_node)
    builder.add_node("plan_search", plan_search_node)
    builder.add_node("approve_plan", approve_plan_node)
    builder.add_node("fetch_postings", fetch_postings_node)
    builder.add_node("split_batches", split_batches_node)
    builder.add_node("analyze_batch", analyze_batch_node)
    builder.add_node("write_brief", write_brief_node)

    builder.add_edge(START, "intake")
    builder.add_edge("intake", "check_clarity")
    builder.add_conditional_edges("check_clarity", route_clarity, {"plan_search": "plan_search", "check_clarity": "check_clarity"})
    builder.add_edge("plan_search", "approve_plan")
    builder.add_conditional_edges("approve_plan", route_plan_approval, {"fetch_postings": "fetch_postings", "plan_search": "plan_search"})
    builder.add_edge("fetch_postings", "split_batches")

    # Parallel Batch Analysis using Send API
    builder.add_conditional_edges(
        "split_batches",
        lambda state: [Send("analyze_batch", {"batch": b, "request": state.get("request")}) for b in state.get("batches", [[]])]
    )

    builder.add_edge("analyze_batch", "write_brief")
    builder.add_edge("write_brief", END)

    memory = MemorySaver()
    store = InMemoryStore()
    return builder.compile(checkpointer=memory, store=store)

app_graph = build_graph()
