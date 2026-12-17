# ============================================================
# REP-00 Prompt Engineering Verification
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import json

from app.prompts import SYSTEM_PROMPT, build_messages


def test_message_structure():
    messages = build_messages({}, {})

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"


def test_system_instruction():
    messages = build_messages({}, {})

    assert messages[0]["content"] == SYSTEM_PROMPT


def test_evidence_serialization():
    evidence = {
        "candidate_id": "REP-00",
        "returned_count": 10,
    }

    messages = build_messages(evidence, {})
    payload = json.loads(messages[1]["content"])

    assert payload["evidence"] == evidence


def test_approved_statements():
    statements = {
        "summary": "REP-00 returned 10 recommendations.",
        "limitation": "Future purchases are not guaranteed.",
    }

    messages = build_messages({}, statements)
    payload = json.loads(messages[1]["content"])

    assert payload["approved_statements"] == statements

    assert payload["required_output"]["statement_order"] == [
        "summary",
        "limitation",
    ]


def test_prompt_restrictions():
    assert "Do not invent products" in SYSTEM_PROMPT
    assert "Do not change recommendation rankings" in SYSTEM_PROMPT
    assert "Return only a JSON object" in SYSTEM_PROMPT