from typing_extensions import TypedDict


class ProductState(TypedDict):
    """Shared state passed across nodes in the LangGraph workflow."""

    product_name: str
    basic_description: str
    features_benefits: str
    target_audience: str
    seo_keywords: str
    marketing_message: str
    final_description: str
    quality_score: int
    iterations: int
    quality_threshold: int
    max_iterations: int
