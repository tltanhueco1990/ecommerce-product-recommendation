# ============================================================
# REP-00 Explanation Service Verification
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import json
from copy import deepcopy

from app.explanation_service import ExplanationService
from app.genai import validate_statement_order

# ============================================================
# 1. Synthetic fixtures
# ============================================================

STATEMENTS = {
    "summary": "Approved summary.",
    "limitation": "Approved limitation.",
}


def sample_result():
    return {
        "candidate_id": "REP-00",
        "task": "primary",
        "requested_k": 5,
        "returned_count": 5,
        "native_count": 5,
        "fallback_count": 0,
        "fallback_enabled": False,
        "complete": True,
        "customer_id": 12347,
        "recommendations": [],
    }


class MockClient:
    """Simulate inference without consuming API resources."""

    def __init__(self, success=True, content=None):
        self.success = success
        self.content = content
        self.calls = 0

    def generate(self, messages):
        self.calls += 1

        payload = json.loads(messages[1]["content"])

        content = self.content

        if content is None:
            content = json.dumps({
                "statement_order": list(
                    payload["approved_statements"]
                )
            })

        return {
            "success": self.success,
            "content": content,
            "model": "synthetic-model",
            "error": None if self.success else "timeout",
            "total_tokens": 100,
        }


# ============================================================
# 2. Output validation
# ============================================================

def test_valid_order():
    content = '{"statement_order":["summary","limitation"]}'

    assert validate_statement_order(
        content, STATEMENTS
    ) == ["summary", "limitation"]


def test_reject_invalid_json():
    assert validate_statement_order(
        "not JSON", STATEMENTS
    ) is None


def test_reject_unknown_statement():
    content = '{"statement_order":["summary","invented"]}'

    assert validate_statement_order(
        content, STATEMENTS
    ) is None


def test_reject_missing_statement():
    content = '{"statement_order":["summary"]}'

    assert validate_statement_order(
        content, STATEMENTS
    ) is None


def test_reject_duplicate_statement():
    content = '{"statement_order":["summary","summary"]}'

    assert validate_statement_order(
        content, STATEMENTS
    ) is None


def test_reject_additional_claim():
    content = json.dumps({
        "statement_order": ["summary", "limitation"],
        "claim": "Guaranteed purchase.",
    })

    assert validate_statement_order(
        content, STATEMENTS
    ) is None


# ============================================================
# 3. Explanation orchestration
# ============================================================

def test_disabled_explanation():
    client = MockClient()

    service = ExplanationService(
        enabled=False,
        client=client,
    )

    result = service.explain(sample_result())

    assert result["source"] == "deterministic"
    assert result["status"] == "disabled"
    assert client.calls == 0


def test_successful_explanation():
    service = ExplanationService(
        enabled=True,
        client=MockClient(),
    )

    result = service.explain(sample_result())

    assert result["source"] == "genai"
    assert result["status"] == "success"
    assert result["total_tokens"] == 100


def test_provider_failure():
    service = ExplanationService(
        enabled=True,
        client=MockClient(success=False),
    )

    result = service.explain(sample_result())

    assert result["source"] == "deterministic"
    assert result["status"] == "timeout"


def test_validation_failure():
    service = ExplanationService(
        enabled=True,
        client=MockClient(content="Invalid output"),
    )

    result = service.explain(sample_result())

    assert result["source"] == "deterministic"
    assert result["status"] == "validation_rejected"


def test_recommendations_unchanged():
    recommendation_result = sample_result()
    original = deepcopy(recommendation_result)

    service = ExplanationService(
        enabled=True,
        client=MockClient(),
    )

    service.explain(recommendation_result)

    assert recommendation_result == original