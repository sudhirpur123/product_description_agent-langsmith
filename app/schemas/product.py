from typing import Optional

from pydantic import BaseModel, Field


class ProductDescriptionRequest(BaseModel):
    product_name: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Name of the product to generate a marketing description for.",
        examples=["Smart Water Bottle"],
    )
    quality_threshold: Optional[int] = Field(
        default=None,
        ge=1,
        le=10,
        description="Minimum quality score (1-10) required to exit the improvement loop.",
    )
    max_iterations: Optional[int] = Field(
        default=None,
        ge=1,
        le=15,
        description="Maximum number of improvement loop iterations.",
    )


class ProductDescriptionResponse(BaseModel):
    product_name: str
    basic_description: str
    features_benefits: str
    target_audience: str
    seo_keywords: str
    marketing_message: str
    final_description: str
    quality_score: int
    iterations: int


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    model: str
    openrouter_configured: bool
    langsmith_tracing_enabled: bool
    langsmith_project: str
