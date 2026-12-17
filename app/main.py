
# ============================================================
# REP-00 FastAPI Application
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

from contextlib import asynccontextmanager
from time import perf_counter

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.cloudflare_client import CloudflareClient
from app.explanation_service import ExplanationService
from app.monitoring import OperationalMonitor
from app.schemas import (
    RecommendationRequest,
    RecommendationResponse,
)
from app.service import RecommendationService
from app.settings import PROJECT_ROOT, load_settings

# ============================================================
# 1. Application configuration
# ============================================================

settings = load_settings()

application_settings = settings["application"]


# ============================================================
# 2. Application lifecycle
# ============================================================

@asynccontextmanager
async def lifespan(application: FastAPI):
    """Initialize application services at startup."""

    application.state.recommender = (
        RecommendationService(settings)
    )

    application.state.monitor = OperationalMonitor()

    genai = settings["genai"]

    application.state.cloudflare = CloudflareClient(
        model=genai.get(
            "model", "@cf/openai/gpt-oss-20b"
        ),
        timeout=genai.get("timeout_seconds", 30),
        max_tokens=genai.get("max_tokens", 512),
    )

    yield


# ============================================================
# 3. FastAPI initialization
# ============================================================

app = FastAPI(
    title=application_settings["name"],
    version=application_settings["version"],
    description=(
        "Historical e-commerce recommendation research "
        "prototype powered by REP-00 with optional "
        "generative AI explanations."
    ),
    lifespan=lifespan,
)


# ============================================================
# Operational monitoring middleware
# ============================================================

@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    """Measure HTTP request latency and response status."""

    if not settings["monitoring"]["enabled"]:
        return await call_next(request)

    if request.url.path == "/api/metrics":
        return await call_next(request)

    started_at = perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code

        return response

    finally:
        latency_ms = (
                             perf_counter() - started_at
                     ) * 1000

        request.app.state.monitor.record_request(
            status_code=status_code,
            latency_ms=latency_ms,
        )


# ============================================================
# Front-end resources
# ============================================================

app.mount(
    "/static",
    StaticFiles(directory=PROJECT_ROOT / "app" / "static"),
    name="static",
)

templates = Jinja2Templates(
    directory=PROJECT_ROOT / "app" / "templates"
)


# ============================================================
# 4. Application landing endpoint
# ============================================================

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    """Render the recommendation dashboard."""

    return templates.TemplateResponse(
        request=request,
        name="index.html",
    )


# ============================================================
# 5. Health endpoint
# ============================================================

@app.get("/health")
def health(request: Request):
    """Confirm that the recommendation service is loaded."""

    service = request.app.state.recommender

    return {
        "status": "healthy",
        "model_loaded": True,
        "candidate_id": service.artifact["candidate_id"],
    }


# ============================================================
# 6. Model metadata endpoint
# ============================================================

@app.get("/api/model")
def model_metadata(request: Request):
    """Return non-customer-specific model metadata."""

    service = request.app.state.recommender

    return service.get_metadata()


# ============================================================
# 7. Recommendation endpoint
# ============================================================

@app.post(
    "/api/recommend",
    response_model=RecommendationResponse,
)
def generate_recommendations(
        payload: RecommendationRequest,
        request: Request,
):
    """Generate recommendations and validated explanations."""

    service = request.app.state.recommender

    result = service.get_recommendations(
        customer_id=payload.customer_id,
        k=payload.k,
        task=payload.task,
        use_fallback=payload.use_fallback,
    )

    genai_enabled = (
            settings["genai"]["enabled"]
            and payload.use_genai
    )

    explanation_service = ExplanationService(
        enabled=genai_enabled,
        client=request.app.state.cloudflare,
    )

    result["explanation"] = (
        explanation_service.explain(result)
    )

    if settings["monitoring"]["enabled"]:
        monitor = request.app.state.monitor

        monitor.record_recommendation(result)
        monitor.record_explanation(result.get("explanation"))

    return result


# ============================================================
# Operational metrics endpoint
# ============================================================

@app.get("/api/metrics", tags=["Monitoring"])
def get_metrics(request: Request):
    """Return aggregate operational metrics."""

    return request.app.state.monitor.snapshot()


# ============================================================
# 8. Local application execution
# ============================================================

if __name__ == "__main__":

    uvicorn.run(
        app,
        host=application_settings["host"],
        port=application_settings["port"],
        access_log=False,
    )
