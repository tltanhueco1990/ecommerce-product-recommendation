
# ============================================================
# REP-00 Operational Monitoring
# AIM PGDAIML - Pillar 5 Capstone
# Steps 8 and 9: MLOps and GenAI Monitoring
# ============================================================

import logging
from collections import deque
from math import ceil
from threading import Lock
from time import perf_counter

logger = logging.getLogger("rep00.monitoring")


# ============================================================
# 1. Monitoring state
# ============================================================

class OperationalMonitor:
    """Track process-local operational metrics."""

    def __init__(self, latency_window=1000):

        self.started_at = perf_counter()
        self.lock = Lock()

        self.request_count = 0
        self.success_count = 0
        self.error_count = 0

        self.recommendation_requests = 0
        self.complete_recommendations = 0
        self.fallback_requests = 0

        self.latencies = deque(maxlen=latency_window)

        # GenAI monitoring
        self.explanation_requests = 0
        self.genai_success_count = 0
        self.deterministic_count = 0
        self.genai_disabled_count = 0
        self.genai_fallback_count = 0

        self.genai_latencies = deque(maxlen=latency_window)

        self.genai_prompt_tokens = 0
        self.genai_completion_tokens = 0
        self.genai_total_tokens = 0
        self.genai_neurons = 0.0


    # ========================================================
    # 2. HTTP request monitoring
    # ========================================================

    def record_request(self, status_code, latency_ms):

        with self.lock:

            self.request_count += 1

            if status_code < 400:
                self.success_count += 1
            else:
                self.error_count += 1

            self.latencies.append(latency_ms)

        logger.info(
            "Request completed | status=%s | latency_ms=%.2f",
            status_code,
            latency_ms,
        )


    # ========================================================
    # 3. Recommendation monitoring
    # ========================================================

    def record_recommendation(self, result):

        with self.lock:

            self.recommendation_requests += 1

            if result["complete"]:
                self.complete_recommendations += 1

            if result["fallback_count"] > 0:
                self.fallback_requests += 1

        logger.info(
            "Recommendation generated | task=%s | "
            "returned=%s | native=%s | fallback=%s",
            result["task"],
            result["returned_count"],
            result["native_count"],
            result["fallback_count"],
        )


    # ========================================================
    # 4. Explanation monitoring
    # ========================================================

    def record_explanation(self, explanation):

        if explanation is None:
            return

        source = explanation["source"]
        status = explanation["status"]

        with self.lock:

            self.explanation_requests += 1

            if source == "genai" and status == "success":
                self.genai_success_count += 1

            elif source == "deterministic":

                self.deterministic_count += 1

                if status == "disabled":
                    self.genai_disabled_count += 1
                else:
                    self.genai_fallback_count += 1

            latency = explanation.get("latency_ms")

            if latency is not None and status != "disabled":
                self.genai_latencies.append(latency)

            self.genai_prompt_tokens += (
                    explanation.get("prompt_tokens") or 0
            )

            self.genai_completion_tokens += (
                    explanation.get("completion_tokens") or 0
            )

            self.genai_total_tokens += (
                    explanation.get("total_tokens") or 0
            )

            self.genai_neurons += (
                    explanation.get("neurons") or 0.0
            )

        logger.info(
            "Explanation generated | source=%s | status=%s",
            source,
            status,
        )


    # ========================================================
    # 5. Metric calculations
    # ========================================================

    @staticmethod
    def percentage(numerator, denominator):

        if denominator == 0:
            return None

        return round(numerator / denominator * 100, 2)

    @staticmethod
    def latency_summary(samples):

        latencies = sorted(samples)

        if not latencies:
            return None, None

        mean_latency = sum(latencies) / len(latencies)

        p95_latency = latencies[
            ceil(0.95 * len(latencies)) - 1
            ]

        return round(mean_latency, 3), round(p95_latency, 3)


    # ========================================================
    # 6. Monitoring snapshot
    # ========================================================

    def snapshot(self):

        with self.lock:

            mean_latency, p95_latency = (
                self.latency_summary(self.latencies)
            )

            genai_mean, genai_p95 = (
                self.latency_summary(self.genai_latencies)
            )

            genai_outcomes = (
                    self.genai_success_count
                    + self.genai_fallback_count
            )

            return {
                "uptime_seconds": round(
                    perf_counter() - self.started_at, 2
                ),
                "request_count": self.request_count,
                "success_count": self.success_count,
                "error_count": self.error_count,
                "error_rate_pct": self.percentage(
                    self.error_count,
                    self.request_count,
                ),
                "latency_sample_count": len(self.latencies),
                "mean_latency_ms": mean_latency,
                "p95_latency_ms": p95_latency,
                "recommendation_requests": (
                    self.recommendation_requests
                ),
                "complete_recommendations": (
                    self.complete_recommendations
                ),
                "completeness_rate_pct": self.percentage(
                    self.complete_recommendations,
                    self.recommendation_requests,
                ),
                "fallback_requests": self.fallback_requests,
                "fallback_utilization_pct": self.percentage(
                    self.fallback_requests,
                    self.recommendation_requests,
                ),
                "genai": {
                    "explanation_requests": (
                        self.explanation_requests
                    ),
                    "successful_explanations": (
                        self.genai_success_count
                    ),
                    "deterministic_explanations": (
                        self.deterministic_count
                    ),
                    "disabled_requests": (
                        self.genai_disabled_count
                    ),
                    "fallback_explanations": (
                        self.genai_fallback_count
                    ),
                    "success_rate_pct": self.percentage(
                        self.genai_success_count,
                        genai_outcomes,
                    ),
                    "latency_sample_count": len(
                        self.genai_latencies
                    ),
                    "mean_latency_ms": genai_mean,
                    "p95_latency_ms": genai_p95,
                    "prompt_tokens": self.genai_prompt_tokens,
                    "completion_tokens": (
                        self.genai_completion_tokens
                    ),
                    "total_tokens": self.genai_total_tokens,
                    "neurons_consumed": round(
                        self.genai_neurons, 4
                    ),
                },
            }
