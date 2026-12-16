# ============================================================
# REP-00 API Integration Tests
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.settings import PROJECT_ROOT, load_settings

# ============================================================
# 1. Test client fixture
# ============================================================

@pytest.fixture(scope="module")
def client():
    """Initialize FastAPI with its application lifecycle."""

    settings = load_settings()

    artifact_path = (
            PROJECT_ROOT / settings["model"]["artifact_path"]
    )

    if not artifact_path.is_file():
        pytest.skip("Historical artifact not available.")

    with TestClient(app) as test_client:
        yield test_client


# ============================================================
# 2. Application availability
# ============================================================

def test_dashboard(client):

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "REP-00" in response.text


def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "model_loaded": True,
        "candidate_id": "REP-00",
    }


def test_model_metadata(client):

    response = client.get("/api/model")

    assert response.status_code == 200

    data = response.json()

    assert data["candidate_id"] == "REP-00"
    assert data["known_customers"] == 4082
    assert data["catalog_size"] == 3623


def test_openapi_documentation(client):

    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/api/recommend" in response.json()["paths"]


# ============================================================
# 3. Static resources
# ============================================================

@pytest.mark.parametrize(
    "path",
    [
        "/static/css/style.css",
        "/static/js/app.js",
    ],
)
def test_static_resources(client, path):

    response = client.get(path)

    assert response.status_code == 200
    assert len(response.content) > 0


# ============================================================
# 4. Recommendation requests
# ============================================================

def test_primary_recommendations(client):

    response = client.post(
        "/api/recommend",
        json={
            "customer_id": 12347,
            "k": 10,
            "task": "primary",
            "use_fallback": False,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["returned_count"] == 10
    assert data["native_count"] == 10
    assert data["fallback_count"] == 0
    assert data["recommendations"][0]["stock_code"] == "22375"


def test_default_configuration(client):

    response = client.post(
        "/api/recommend",
        json={"customer_id": 12347},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["requested_k"] == 10
    assert data["task"] == "primary"
    assert data["fallback_enabled"] is False


@pytest.mark.parametrize(
    "fallback, expected_count",
    [
        (False, 0),
        (True, 10),
    ],
)
def test_discovery(client, fallback, expected_count):

    response = client.post(
        "/api/recommend",
        json={
            "customer_id": 12347,
            "k": 10,
            "task": "discovery",
            "use_fallback": fallback,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["returned_count"] == expected_count
    assert data["native_count"] == 0
    assert data["fallback_count"] == expected_count


# ============================================================
# 5. Request validation
# ============================================================

@pytest.mark.parametrize(
    "payload",
    [
        {"customer_id": 12347, "k": 500},
        {"customer_id": -1},
        {"customer_id": 0},
        {"customer_id": 1000000},
        {"customer_id": "invalid"},
        {"customer_id": 12347, "task": "banana"},
        {"customer_id": 12347, "unexpected": True},
        {},
    ],
)
def test_invalid_requests(client, payload):

    response = client.post(
        "/api/recommend",
        json=payload,
    )

    assert response.status_code == 422
    assert "detail" in response.json()


# ============================================================
# 6. Unsupported endpoint
# ============================================================

def test_unknown_endpoint(client):

    response = client.get("/unknown-endpoint")

    assert response.status_code == 404