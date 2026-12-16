# ============================================================
# REP-00 Recommendation Service Tests
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import pytest

from app.service import RecommendationService
from app.settings import PROJECT_ROOT, load_settings

# ============================================================
# 1. Test fixtures
# ============================================================

EXPECTED_RANKING = [
    "22375",
    "22727",
    "84558A",
    "21731",
    "22196",
    "22371",
    "22423",
    "22725",
    "20719",
    "21791",
]


@pytest.fixture(scope="module")
def service():
    """Initialize the historical recommendation service."""

    settings = load_settings()

    artifact_path = (
            PROJECT_ROOT / settings["model"]["artifact_path"]
    )

    if not artifact_path.is_file():
        pytest.skip("Historical artifact not available.")

    return RecommendationService(settings)


# ============================================================
# 2. Artifact and metadata verification
# ============================================================

def test_model_metadata(service):

    metadata = service.get_metadata()

    assert metadata["candidate_id"] == "REP-00"
    assert metadata["known_customers"] == 4082
    assert metadata["catalog_size"] == 3623


def test_artifact_integrity(service):

    assert (
            service.artifact_sha256
            == service.settings["model"]["expected_sha256"]
    )


# ============================================================
# 3. Native primary recommendations
# ============================================================

def test_original_ranking(service):

    result = service.get_recommendations(12347)

    products = [
        item["stock_code"]
        for item in result["recommendations"]
    ]

    assert products == EXPECTED_RANKING
    assert result["native_count"] == 10
    assert result["fallback_count"] == 0
    assert result["complete"] is True


@pytest.mark.parametrize("k", [5, 10, 20])
def test_supported_recommendation_sizes(service, k):

    result = service.get_recommendations(
        customer_id=12347,
        k=k,
    )

    assert result["requested_k"] == k
    assert result["returned_count"] == k


# ============================================================
# 4. Discovery behavior
# ============================================================

def test_native_discovery(service):

    result = service.get_recommendations(
        customer_id=12347,
        task="discovery",
        use_fallback=False,
    )

    assert result["returned_count"] == 0
    assert result["recommendations"] == []
    assert result["complete"] is False


def test_fallback_discovery(service):

    result = service.get_recommendations(
        customer_id=12347,
        task="discovery",
        use_fallback=True,
    )

    assert result["returned_count"] == 10
    assert result["native_count"] == 0
    assert result["fallback_count"] == 10
    assert result["complete"] is True

    assert all(
        item["source"] == "fallback"
        for item in result["recommendations"]
    )


def test_discovery_excludes_history(service):

    result = service.get_recommendations(
        customer_id=12347,
        task="discovery",
        use_fallback=True,
    )

    historical_products = set(
        service.customer_rankings[12347.0]
    )

    recommended_products = {
        item["stock_code"]
        for item in result["recommendations"]
    }

    assert historical_products.isdisjoint(
        recommended_products
    )


# ============================================================
# 5. Cold-start behavior
# ============================================================

def test_unknown_customer_native(service):

    result = service.get_recommendations(
        customer_id=999999,
        use_fallback=False,
    )

    assert result["known_customer"] is False
    assert result["returned_count"] == 0


def test_unknown_customer_fallback(service):

    result = service.get_recommendations(
        customer_id=999999,
        use_fallback=True,
    )

    assert result["known_customer"] is False
    assert result["returned_count"] == 10
    assert result["fallback_count"] == 10


# ============================================================
# 6. Ranking integrity
# ============================================================

def test_unique_products(service):

    result = service.get_recommendations(
        customer_id=12347,
        task="discovery",
        use_fallback=True,
    )

    products = [
        item["stock_code"]
        for item in result["recommendations"]
    ]

    assert len(products) == len(set(products))


def test_sequential_ranks(service):

    result = service.get_recommendations(12347)

    ranks = [
        item["rank"]
        for item in result["recommendations"]
    ]

    assert ranks == list(range(1, 11))


def test_native_prefix_preserved(service):

    customer_id = next(
        customer
        for customer, products
        in service.customer_rankings.items()
        if 0 < len(products) < 10
    )

    native = service.get_recommendations(
        customer_id=customer_id,
        use_fallback=False,
    )

    completed = service.get_recommendations(
        customer_id=customer_id,
        use_fallback=True,
    )

    native_count = native["returned_count"]

    assert (
            completed["recommendations"][:native_count]
            == native["recommendations"]
    )

    assert completed["returned_count"] == 10

    assert (
            completed["fallback_count"]
            == 10 - native_count
    )

    assert all(
        item["source"] == "fallback"
        for item in completed["recommendations"][native_count:]
    )


# ============================================================
# 7. Invalid configuration
# ============================================================

def test_invalid_k(service):

    with pytest.raises(ValueError):
        service.get_recommendations(
            customer_id=12347,
            k=500,
        )


def test_invalid_task(service):

    with pytest.raises(ValueError):
        service.get_recommendations(
            customer_id=12347,
            task="banana",
        )