
# ============================================================
# REP-00 Explanation Service
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

from app.cloudflare_client import CloudflareClient
from app.genai import (
    build_evidence,
    build_statements,
    deterministic_explanation,
    render_explanation,
    validate_statement_order,
)
from app.prompts import build_messages

# ============================================================
# 1. Explanation orchestration
# ============================================================


class ExplanationService:
    """Generate validated explanations without changing rankings."""

    def __init__(self, enabled=False, client=None):
        self.enabled = enabled

        self.client = (
            client if client is not None
            else CloudflareClient()
        )

    def explain(self, recommendation_result):
        """Return an explanation and inference metadata."""

        evidence = build_evidence(recommendation_result)
        statements = build_statements(evidence)

        result = {
            "text": deterministic_explanation(evidence),
            "source": "deterministic",
            "model": None,
            "status": "disabled",
            "latency_ms": None,
            "prompt_tokens": None,
            "completion_tokens": None,
            "total_tokens": None,
            "neurons": None,
        }

        if not self.enabled:
            return result

        messages = build_messages(evidence, statements)

        inference = self.client.generate(messages)

        for field in (
                "latency_ms",
                "prompt_tokens",
                "completion_tokens",
                "total_tokens",
                "neurons",
        ):
            result[field] = inference.get(field)

        if not inference["success"]:
            result["status"] = inference["error"]
            return result

        order = validate_statement_order(
            inference["content"],
            statements,
        )

        if order is None:
            result["status"] = "validation_rejected"
            return result

        result["text"] = render_explanation(
            order,
            statements,
        )

        result["source"] = "genai"
        result["model"] = inference["model"]
        result["status"] = "success"

        return result
