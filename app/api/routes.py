import logging

from fastapi import APIRouter, HTTPException, status

from app.agent.graph import get_workflow
from app.agent.state import ProductState
from app.core.config import get_settings
from app.schemas.product import (
    HealthResponse,
    ProductDescriptionRequest,
    ProductDescriptionResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """Return service health and configuration status."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        model=settings.llm_model,
        openrouter_configured=bool(settings.openrouter_api_key),
        langsmith_tracing_enabled=bool(
            settings.langsmith_tracing and settings.langsmith_api_key
        ),
        langsmith_project=settings.langsmith_project,
    )


@router.get("/api/v1/workflow/mermaid", tags=["Workflow"])
async def get_workflow_diagram() -> dict:
    """Return the compiled LangGraph workflow topology as Mermaid markdown."""
    workflow = get_workflow()
    return {"mermaid": workflow.get_graph().draw_mermaid()}


@router.post(
    "/api/v1/product-description",
    response_model=ProductDescriptionResponse,
    tags=["Agent"],
)
async def generate_product_description(
    payload: ProductDescriptionRequest,
) -> ProductDescriptionResponse:
    """Run the LangGraph parallel + iterative refinement agent for a product."""
    settings = get_settings()

    if not settings.openrouter_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OPENROUTER_API_KEY is not configured. Add it to your .env file and restart.",
        )

    workflow = get_workflow()

    initial_state: ProductState = {
        "product_name": payload.product_name.strip(),
        "basic_description": "",
        "features_benefits": "",
        "target_audience": "",
        "seo_keywords": "",
        "marketing_message": "",
        "final_description": "",
        "quality_score": 0,
        "iterations": 0,
        "quality_threshold": (
            payload.quality_threshold
            if payload.quality_threshold is not None
            else settings.quality_threshold
        ),
        "max_iterations": (
            payload.max_iterations
            if payload.max_iterations is not None
            else settings.max_improvement_iterations
        ),
    }

    try:
        result = await workflow.ainvoke(initial_state)
    except Exception as exc:
        logger.exception("Workflow execution failed for product '%s'", payload.product_name)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Agent execution failed: {exc}",
        ) from exc

    return ProductDescriptionResponse(
        product_name=result["product_name"],
        basic_description=result["basic_description"],
        features_benefits=result["features_benefits"],
        target_audience=result["target_audience"],
        seo_keywords=result["seo_keywords"],
        marketing_message=result["marketing_message"],
        final_description=result["final_description"],
        quality_score=result["quality_score"],
        iterations=result["iterations"],
    )
