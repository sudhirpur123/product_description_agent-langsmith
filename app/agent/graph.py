from functools import lru_cache
from typing import Literal

from langgraph.graph import END, START, StateGraph

from app.agent.nodes import (
    add_features,
    create_marketing_message,
    evaluate_quality,
    generate_basic_description,
    generate_seo_keywords,
    identify_audience,
    improve_description,
    polish_final_description,
)
from app.agent.state import ProductState


def _should_improve(state: ProductState) -> Literal["improve", "end"]:
    """Route back to improvement loop if score is below threshold and budget remains."""
    if (
        state["quality_score"] < state["quality_threshold"]
        and state["iterations"] < state["max_iterations"]
    ):
        return "improve"
    return "end"


def build_workflow():
    """Construct and compile the parallel + looping LangGraph product description workflow."""
    workflow = StateGraph(ProductState)

    # Nodes
    workflow.add_node("basic", generate_basic_description)
    workflow.add_node("features", add_features)
    workflow.add_node("audience", identify_audience)
    workflow.add_node("seo", generate_seo_keywords)
    workflow.add_node("marketing", create_marketing_message)
    workflow.add_node("final", polish_final_description)
    workflow.add_node("evaluate", evaluate_quality)
    workflow.add_node("improve", improve_description)

    # Start -> basic
    workflow.add_edge(START, "basic")

    # Parallel fan-out
    workflow.add_edge("basic", "features")
    workflow.add_edge("basic", "audience")
    workflow.add_edge("basic", "seo")

    # Fan-in (merge)
    workflow.add_edge(["features", "audience", "seo"], "marketing")
    workflow.add_edge("marketing", "final")

    # Quality evaluation loop
    workflow.add_edge("final", "evaluate")
    workflow.add_conditional_edges(
        "evaluate",
        _should_improve,
        {
            "improve": "improve",
            "end": END,
        },
    )
    workflow.add_edge("improve", "evaluate")

    return workflow.compile()


@lru_cache
def get_workflow():
    """Return a singleton compiled LangGraph workflow."""
    return build_workflow()
