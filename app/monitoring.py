# ============================================================
# REP-00 Operational Monitoring
# AIM PGDAIML - Pillar 5 Capstone
# ============================================================

import logging
from collections import deque
from math import ceil
from threading import Lock
from time import perf_counter

# ============================================================
# 1. Operational logger
# ============================================================

logger = logging.getLogger("rep00.monitoring")


# ============================================================
# 2. Monitoring state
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


    # ========================================================
    # 3. HTTP request monitoring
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
    # 4. Recommendation monitoring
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
    # 5. Metric calculations
    # ========================================================

    @staticmethod
    def percentage(numerator, denominator):

        if denominator == 0:
            return None

        return round(
            numerator / denominator * 100,
            2,
            )


    # ========================================================
    # 6. Monitoring snapshot
    # ========================================================

    def snapshot(self):

        with self.lock:

            latencies = sorted(self.latencies)

            mean_latency = (
                sum(latencies) / len(latencies)
                if latencies
                else None
            )

            p95_latency = (
                latencies[ceil(0.95 * len(latencies)) - 1]
                if latencies
                else None
            )

            return {
                "uptime_seconds": round(
                    perf_counter() - self.started_at,
                    2,
                    ),
                "request_count": self.request_count,
                "success_count": self.success_count,
                "error_count": self.error_count,
                "error_rate_pct": self.percentage(
                    self.error_count,
                    self.request_count,
                ),
                "latency_sample_count": len(latencies),
                "mean_latency_ms": (
                    round(mean_latency, 3)
                    if mean_latency is not None
                    else None
                ),
                "p95_latency_ms": (
                    round(p95_latency, 3)
                    if p95_latency is not None
                    else None
                ),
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
            }