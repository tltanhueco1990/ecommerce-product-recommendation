
# ============================================================
# REP-00 Application Configuration
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

from pathlib import Path

import yaml

from src.model_artifact import load_configuration

# ============================================================
# 1. Project paths
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEPLOYMENT_CONFIG_PATH = (
        PROJECT_ROOT / "configs" / "deployment.yaml"
)


# ============================================================
# 2. GenAI configuration validation
# ============================================================

def validate_genai_settings(genai):
    """Validate hosted inference configuration."""

    if not isinstance(genai, dict):
        raise TypeError("Invalid GenAI configuration.")

    timeout = genai.get("timeout_seconds", 30)
    max_tokens = genai.get("max_tokens", 512)

    checks = {
        "enabled": isinstance(
            genai.get("enabled"), bool
        ),
        "provider": (
                genai.get("provider", "cloudflare")
                == "cloudflare"
        ),
        "model": (
                genai.get(
                    "model", "@cf/openai/gpt-oss-20b"
                ) == "@cf/openai/gpt-oss-20b"
        ),
        "timeout_seconds": (
                type(timeout) in (int, float)
                and 0 < timeout <= 60
        ),
        "max_tokens": (
                type(max_tokens) is int
                and 1 <= max_tokens <= 1024
        ),
    }

    failed_checks = [
        name for name, passed in checks.items()
        if not passed
    ]

    if failed_checks:
        raise ValueError(
            f"Invalid GenAI settings: {failed_checks}"
        )


# ============================================================
# 3. Deployment configuration
# ============================================================

def load_settings(file_path=DEPLOYMENT_CONFIG_PATH):
    """Load and validate application deployment settings."""

    with Path(file_path).open("r", encoding="utf-8") as file:
        settings = yaml.safe_load(file)

    if not isinstance(settings, dict):
        raise TypeError("Invalid deployment configuration.")

    required_sections = {
        "application",
        "model",
        "recommendation",
        "monitoring",
        "genai",
    }

    if not required_sections.issubset(settings):
        raise ValueError(
            "Missing deployment configuration sections."
        )

    model = settings["model"]
    recommendation = settings["recommendation"]

    config_path = PROJECT_ROOT / model["config_path"]
    locked_config = load_configuration(config_path)

    checks = {
        "candidate_id": (
                model["candidate_id"]
                == locked_config["candidate_id"]
        ),
        "schema_version": (
                model["artifact_schema_version"]
                == locked_config["artifact_schema_version"]
        ),
        "default_k": (
                recommendation["default_k"]
                == locked_config["evaluation"]["primary_k"]
        ),
        "allowed_k": (
                recommendation["allowed_k"]
                == locked_config["evaluation"]["k_values"]
        ),
        "default_task": (
                recommendation["default_task"]
                in {"primary", "discovery"}
        ),
        "default_fallback": (
            isinstance(
                recommendation["default_fallback"], bool
            )
        ),
    }

    failed_checks = [
        name for name, passed in checks.items()
        if not passed
    ]

    if failed_checks:
        raise ValueError(
            f"Invalid deployment settings: {failed_checks}"
        )

    validate_genai_settings(settings["genai"])

    return settings
