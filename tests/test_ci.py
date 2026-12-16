# ==================================================
# REP-00 Artifact-Independent CI Tests
# AIM PGDAIML - Pillar 5 Capstone
# ==================================================

import pytest

from src.recommendation import recommend

# ==================================================
# 1. Synthetic test fixtures
# ==================================================

@pytest.fixture
def synthetic_rankings():
    """Return fictional customer purchase rankings."""

    return {
        1.0: ("A", "B", "C"),
        2.0: ("D", "E"),
    }


@pytest.fixture
def synthetic_popularity():
    """Return a fictional global popularity ranking."""

    return ("A", "B", "C", "D", "E", "F", "G")


# ==================================================
# 2. Native recommendation tests
# ==================================================

def test_native_primary(
        synthetic_rankings,
        synthetic_popularity,
):
    result = recommend(
        customer_id=1.0,
        customer_rankings=synthetic_rankings,
        popularity_ranking=synthetic_popularity,
        k=5,
        task="primary",
        use_fallback=False,
    )

    assert result == ("A", "B", "C")


def test_native_discovery(
        synthetic_rankings,
        synthetic_popularity,
):
    result = recommend(
        customer_id=1.0,
        customer_rankings=synthetic_rankings,
        popularity_ranking=synthetic_popularity,
        k=5,
        task="discovery",
        use_fallback=False,
    )

    assert result == ()


# ==================================================
# 3. Fallback recommendation tests
# ==================================================

def test_primary_fallback(
        synthetic_rankings,
        synthetic_popularity,
):
    result = recommend(
        customer_id=1.0,
        customer_rankings=synthetic_rankings,
        popularity_ranking=synthetic_popularity,
        k=5,
        task="primary",
        use_fallback=True,
    )

    assert result == ("A", "B", "C", "D", "E")


def test_discovery_excludes_history(
        synthetic_rankings,
        synthetic_popularity,
):
    result = recommend(
        customer_id=1.0,
        customer_rankings=synthetic_rankings,
        popularity_ranking=synthetic_popularity,
        k=5,
        task="discovery",
        use_fallback=True,
    )

    assert result == ("D", "E", "F", "G")


# ==================================================
# 4. Unknown customer tests
# ==================================================

def test_unknown_customer_native(
        synthetic_rankings,
        synthetic_popularity,
):
    result = recommend(
        customer_id=999.0,
        customer_rankings=synthetic_rankings,
        popularity_ranking=synthetic_popularity,
        k=5,
        task="primary",
        use_fallback=False,
    )

    assert result == ()


def test_unknown_customer_fallback(
        synthetic_rankings,
        synthetic_popularity,
):
    result = recommend(
        customer_id=999.0,
        customer_rankings=synthetic_rankings,
        popularity_ranking=synthetic_popularity,
        k=5,
        task="primary",
        use_fallback=True,
    )

    assert result == ("A", "B", "C", "D", "E")


# ==================================================
# 5. Input validation tests
# ==================================================

@pytest.mark.parametrize("invalid_k", [0, -1])
def test_invalid_k(
        synthetic_rankings,
        synthetic_popularity,
        invalid_k,
):
    with pytest.raises(ValueError):
        recommend(
            customer_id=1.0,
            customer_rankings=synthetic_rankings,
            popularity_ranking=synthetic_popularity,
            k=invalid_k,
        )

def test_k_exceeds_available_history(
        synthetic_rankings,
        synthetic_popularity,
):
    result = recommend(
        customer_id=1.0,
        customer_rankings=synthetic_rankings,
        popularity_ranking=synthetic_popularity,
        k=500,
        task="primary",
        use_fallback=False,
    )

    assert result == ("A", "B", "C")

def test_invalid_task(
        synthetic_rankings,
        synthetic_popularity,
):
    with pytest.raises(ValueError):
        recommend(
            customer_id=1.0,
            customer_rankings=synthetic_rankings,
            popularity_ranking=synthetic_popularity,
            k=5,
            task="invalid",
        )