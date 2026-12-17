
# ============================================================
# REP-00 GenAI Configuration Verification
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import pytest

from app.settings import validate_genai_settings


def valid_settings():

    return {
        "enabled": True,
        "provider": "cloudflare",
        "model": "@cf/openai/gpt-oss-20b",
        "timeout_seconds": 30,
        "max_tokens": 512,
    }


def test_valid_genai_settings():

    validate_genai_settings(valid_settings())


def test_disabled_genai_settings():

    settings = valid_settings()
    settings["enabled"] = False

    validate_genai_settings(settings)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("enabled", "true"),
        ("provider", "unsupported"),
        ("model", "unknown-model"),
        ("timeout_seconds", 0),
        ("timeout_seconds", 61),
        ("timeout_seconds", True),
        ("max_tokens", 0),
        ("max_tokens", 1025),
        ("max_tokens", True),
    ],
)
def test_invalid_genai_settings(field, value):

    settings = valid_settings()
    settings[field] = value

    with pytest.raises(ValueError, match=field):
        validate_genai_settings(settings)


def test_invalid_configuration_type():

    with pytest.raises(TypeError):
        validate_genai_settings([])
