# ============================================================
# REP-00 Generative AI Verification
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

from app.genai import (
    build_evidence,
    deterministic_explanation,
)


def sample_result(**overrides):
    """Construct synthetic recommendation evidence."""

    result = {
        "candidate_id": "REP-00",
        "customer_id": 12347,
        "known_customer": True,
        "task": "primary",
        "requested_k": 10,
        "returned_count": 10,
        "native_count": 10,
        "fallback_count": 0,
        "fallback_enabled": False,
        "complete": True,
        "recommendations": [
            {
                "rank": 1,
                "stock_code": "SYNTHETIC-001",
                "source": "native",
            }
        ],
    }

    result.update(overrides)

    return result


def test_evidence_minimization():
    evidence = build_evidence(sample_result())

    assert len(evidence) == 8
    assert "customer_id" not in evidence
    assert "known_customer" not in evidence
    assert "recommendations" not in evidence


def test_original_result_unchanged():
    result = sample_result()
    original = sample_result()

    build_evidence(result)

    assert result == original


def test_native_explanation():
    evidence = build_evidence(sample_result())

    explanation = deterministic_explanation(evidence)

    assert "10 of 10" in explanation
    assert "native repeat-purchase ranking" in explanation


def test_empty_discovery_explanation():
    evidence = build_evidence(
        sample_result(
            task="discovery",
            returned_count=0,
            native_count=0,
            complete=False,
            recommendations=[],
        )
    )

    explanation = deterministic_explanation(evidence)

    assert "0 of 10" in explanation
    assert "No eligible recommendations" in explanation
    assert "Popularity fallback was disabled" in explanation


def test_popularity_fallback_explanation():
    evidence = build_evidence(
        sample_result(
            task="discovery",
            native_count=0,
            fallback_count=10,
            fallback_enabled=True,
        )
    )

    explanation = deterministic_explanation(evidence)

    assert "global popularity fallback" in explanation
    assert "Discovery excludes products" in explanation


def test_mixed_source_explanation():
    evidence = build_evidence(
        sample_result(
            native_count=6,
            fallback_count=4,
            fallback_enabled=True,
        )
    )

    explanation = deterministic_explanation(evidence)

    assert "6 recommendations" in explanation
    assert "4 recommendations" in explanation


def test_no_purchase_guarantee():
    evidence = build_evidence(sample_result())

    explanation = deterministic_explanation(evidence)

    assert "do not represent guaranteed" in explanation