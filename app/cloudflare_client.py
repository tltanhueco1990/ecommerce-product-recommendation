
# ============================================================
# REP-00 Cloudflare Workers AI Client
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import os
from time import perf_counter

import httpx

# ============================================================
# 1. Provider configuration
# ============================================================

DEFAULT_MODEL = "@cf/openai/gpt-oss-20b"


# ============================================================
# 2. Cloudflare inference client
# ============================================================

class CloudflareClient:
    """Execute hosted inference using environment credentials."""

    def __init__(
            self,
            model=DEFAULT_MODEL,
            timeout=30.0,
            max_tokens=512,
    ):
        self.model = model
        self.timeout = timeout
        self.max_tokens = max_tokens

    def generate(self, messages):
        """Return generated content and operational telemetry."""

        started_at = perf_counter()

        account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        api_token = os.getenv("CLOUDFLARE_API_TOKEN")

        result = {
            "success": False,
            "content": None,
            "model": self.model,
            "latency_ms": None,
            "prompt_tokens": None,
            "completion_tokens": None,
            "total_tokens": None,
            "neurons": None,
            "error": None,
        }

        try:
            if not account_id or not api_token:
                result["error"] = "missing_credentials"
                return result

            url = (
                "https://api.cloudflare.com/client/v4/accounts/"
                f"{account_id}/ai/run/{self.model}"
            )

            response = httpx.post(
                url,
                headers={
                    "Authorization": f"Bearer {api_token}",
                    "Content-Type": "application/json",
                },
                json={
                    "messages": messages,
                    "reasoning_effort": "low",
                    "max_tokens": self.max_tokens,
                },
                timeout=self.timeout,
            )

            if response.status_code != 200:
                result["error"] = (
                    f"http_{response.status_code}"
                )
                return result

            payload = response.json()

            if payload.get("success") is not True:
                result["error"] = "provider_failure"
                return result

            inference = payload["result"]

            usage = inference.get("usage") or {}

            result["prompt_tokens"] = usage.get(
                "prompt_tokens"
            )

            result["completion_tokens"] = usage.get(
                "completion_tokens"
            )

            result["total_tokens"] = usage.get(
                "total_tokens"
            )

            result["neurons"] = usage.get("neurons")

            choice = inference["choices"][0]

            if choice.get("finish_reason") != "stop":
                result["error"] = "incomplete_generation"
                return result

            content = choice["message"]["content"]

            if not isinstance(content, str):
                result["error"] = "invalid_content"
                return result

            if not content.strip():
                result["error"] = "empty_content"
                return result

            result["content"] = content
            result["success"] = True

            return result

        except httpx.TimeoutException:
            result["error"] = "timeout"
            return result

        except httpx.RequestError:
            result["error"] = "connection_error"
            return result

        except (
                ValueError,
                KeyError,
                IndexError,
                TypeError,
                AttributeError,
        ):
            result["error"] = "invalid_provider_response"
            return result

        finally:
            result["latency_ms"] = round(
                (perf_counter() - started_at) * 1000,
                3,
                )
