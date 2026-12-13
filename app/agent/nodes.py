import logging
import random

from langchain_core.messages import HumanMessage, SystemMessage

from app.agent.state import ProductState
from app.core.llm import get_llm

logger = logging.getLogger(__name__)


async def generate_basic_description(state: ProductState) -> dict:
    """Step 1: Generate an initial short product description."""
    llm = get_llm()
    response = await llm.ainvoke(
        [
            SystemMessage(content="You generate short product descriptions."),
            HumanMessage(
                content=f"Write a brief description of '{state['product_name']}'."
            ),
        ]
    )
    return {"basic_description": str(response.content)}


# ----------- PARALLEL FAN-OUT NODES -----------


async def add_features(state: ProductState) -> dict:
    """Parallel branch A: Extract key features and benefits."""
    llm = get_llm()
    response = await llm.ainvoke(
        f"List key features and benefits:\n{state['basic_description']}"
    )
    return {"features_benefits": str(response.content)}


async def identify_audience(state: ProductState) -> dict:
    """Parallel branch B: Identify the ideal target audience."""
    llm = get_llm()
    response = await llm.ainvoke(
        f"Who is the ideal target audience for this product?\n{state['basic_description']}"
    )
    return {"target_audience": str(response.content)}


async def generate_seo_keywords(state: ProductState) -> dict:
    """Parallel branch C: Generate SEO keywords for the product."""
    llm = get_llm()
    response = await llm.ainvoke(
        f"Generate SEO keywords for this product:\n{state['basic_description']}"
    )
    return {"seo_keywords": str(response.content)}


# ----------- FAN-IN (MERGE) NODE -----------


async def create_marketing_message(state: ProductState) -> dict:
    """Merge parallel branches into a unified marketing message."""
    llm = get_llm()
    combined = (
        f"Features:\n{state['features_benefits']}\n\n"
        f"Audience:\n{state['target_audience']}\n\n"
        f"SEO:\n{state['seo_keywords']}"
    )
    response = await llm.ainvoke(
        f"Create a compelling marketing message using:\n{combined}"
    )
    return {"marketing_message": str(response.content)}


# ----------- FINAL POLISH -----------


async def polish_final_description(state: ProductState) -> dict:
    """Polish and finalize the marketing message."""
    llm = get_llm()
    response = await llm.ainvoke(
        f"Polish and finalize:\n{state['marketing_message']}"
    )
    return {"final_description": str(response.content)}


# ----------- QUALITY CHECK & LOOP CONTROL -----------


async def evaluate_quality(state: ProductState) -> dict:
    """
    Simulated quality scoring (matching notebook behavior).
    In production systems, replace with an LLM-as-a-judge evaluator.
    """
    score = random.randint(3, 7)
    logger.info(
        "Quality evaluation for '%s' (iteration %d): score=%d (threshold=%d)",
        state["product_name"],
        state["iterations"],
        score,
        state["quality_threshold"],
    )
    return {"quality_score": score}


async def improve_description(state: ProductState) -> dict:
    """Iteratively improve the product description when quality is below threshold."""
    llm = get_llm()
    response = await llm.ainvoke(
        f"Improve this product description to make it more persuasive:\n{state['final_description']}"
    )
    return {
        "final_description": str(response.content),
        "iterations": state["iterations"] + 1,
    }
