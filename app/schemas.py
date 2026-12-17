
# ============================================================
# REP-00 API Schemas
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# ============================================================
# 1. Recommendation request
# ============================================================


class RecommendationRequest(BaseModel):
    """Validate incoming recommendation requests."""

    model_config = ConfigDict(extra="forbid")

    customer_id: int = Field(
        gt=0,
        le=999999,
        description="Historical or prospective customer ID.",
        examples=[12347],
    )

    k: Literal[5, 10, 20] | None = None

    task: Literal["primary", "discovery"] | None = None

    use_fallback: bool | None = None

    use_genai: bool = False


# ============================================================
# 2. Individual recommendation
# ============================================================

class RecommendationItem(BaseModel):
    """Represent a ranked product recommendation."""

    rank: int
    stock_code: str
    source: Literal["native", "fallback"]


# ============================================================
# 3. Explanation response
# ============================================================

class ExplanationResponse(BaseModel):
    """Represent validated explanation content and telemetry."""

    text: str
    source: Literal["deterministic", "genai"]
    model: str | None = None
    status: str

    latency_ms: float | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    neurons: float | None = None


# ============================================================
# 4. Recommendation response
# ============================================================

class RecommendationResponse(BaseModel):
    """Represent the recommendation service response."""

    candidate_id: str
    known_customer: bool
    task: Literal["primary", "discovery"]
    requested_k: int
    returned_count: int
    native_count: int
    fallback_count: int

    fallback_enabled: bool
    complete: bool

    recommendations: list[RecommendationItem]

    explanation: ExplanationResponse | None = None
