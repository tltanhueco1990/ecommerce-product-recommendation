
# ============================================================
# REP-00 Generative AI Explanation Module
# AIM PGDAIML - Pillar 5 Capstone
# Step 9: Generative AI Integration
# ============================================================

import json

# ============================================================
# 1. Approved recommendation evidence
# ============================================================

EVIDENCE_FIELDS = (
    "candidate_id",
    "task",
    "requested_k",
    "returned_count",
    "native_count",
    "fallback_count",
    "fallback_enabled",
    "complete",
)


def build_evidence(result):
    """Extract only approved recommendation evidence."""

    return {
        field: result[field]
        for field in EVIDENCE_FIELDS
    }


# ============================================================
# 2. Approved explanation statements
# ============================================================

def build_statements(evidence):
    """Construct factual statements from approved evidence."""

    requested = evidence["requested_k"]
    returned = evidence["returned_count"]
    native = evidence["native_count"]
    fallback = evidence["fallback_count"]

    statements = {
        "summary": (
            f"REP-00 returned {returned} of "
            f"{requested} requested recommendations."
        ),
    }

    if native > 0:
        statements["native"] = (
            f"{native} recommendations came from "
            "the native repeat-purchase ranking."
        )

    if fallback > 0:
        statements["fallback"] = (
            f"{fallback} recommendations came from "
            "the global popularity fallback."
        )

    if returned == 0:
        statements["empty"] = (
            "No eligible recommendations were returned."
        )

    if not evidence["complete"]:
        statements["incomplete"] = (
            "The requested recommendation list "
            "could not be completely filled."
        )

        if not evidence["fallback_enabled"]:
            statements["fallback_disabled"] = (
                "Popularity fallback was disabled."
            )

    if evidence["task"] == "discovery":
        statements["discovery"] = (
            "Discovery excludes products already "
            "purchased by the customer."
        )

    statements["limitation"] = (
        "These recommendations do not represent "
        "guaranteed future purchases."
    )

    return statements


# ============================================================
# 3. Deterministic explanation
# ============================================================

def deterministic_explanation(evidence):
    """Explain results without external inference."""

    statements = build_statements(evidence)

    return " ".join(statements.values())


# ============================================================
# 4. Generated output validation
# ============================================================

def validate_statement_order(content, statements):
    """Accept only a complete permutation of approved IDs."""

    if not isinstance(content, str):
        return None

    try:
        payload = json.loads(content)
    except json.JSONDecodeError:
        return None

    if not isinstance(payload, dict):
        return None

    if set(payload) != {"statement_order"}:
        return None

    order = payload["statement_order"]

    if not isinstance(order, list):
        return None

    if not all(isinstance(item, str) for item in order):
        return None

    if len(order) != len(statements):
        return None

    if set(order) != set(statements):
        return None

    return order


# ============================================================
# 5. Validated explanation rendering
# ============================================================

def render_explanation(order, statements):
    """Render approved statements in the validated order."""

    return " ".join(
        statements[statement_id]
        for statement_id in order
    )
