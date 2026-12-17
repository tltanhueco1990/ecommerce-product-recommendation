
# ============================================================
# REP-00 Operational Monitoring Verification
# ============================================================

from app.monitoring import OperationalMonitor


def test_initial_genai_metrics():

    monitor = OperationalMonitor()
    metrics = monitor.snapshot()["genai"]

    assert metrics["explanation_requests"] == 0
    assert metrics["successful_explanations"] == 0
    assert metrics["success_rate_pct"] is None
    assert metrics["neurons_consumed"] == 0


def test_successful_genai_monitoring():

    monitor = OperationalMonitor()

    monitor.record_explanation({
        "source": "genai",
        "status": "success",
        "latency_ms": 2000.0,
        "prompt_tokens": 300,
        "completion_tokens": 30,
        "total_tokens": 330,
        "neurons": 6.5,
    })

    metrics = monitor.snapshot()["genai"]

    assert metrics["explanation_requests"] == 1
    assert metrics["successful_explanations"] == 1
    assert metrics["success_rate_pct"] == 100
    assert metrics["mean_latency_ms"] == 2000
    assert metrics["total_tokens"] == 330
    assert metrics["neurons_consumed"] == 6.5


def test_disabled_genai_monitoring():

    monitor = OperationalMonitor()

    monitor.record_explanation({
        "source": "deterministic",
        "status": "disabled",
    })

    metrics = monitor.snapshot()["genai"]

    assert metrics["deterministic_explanations"] == 1
    assert metrics["disabled_requests"] == 1
    assert metrics["fallback_explanations"] == 0
    assert metrics["success_rate_pct"] is None
    assert metrics["total_tokens"] == 0


def test_genai_fallback_monitoring():

    monitor = OperationalMonitor()

    monitor.record_explanation({
        "source": "deterministic",
        "status": "provider_error",
    })

    metrics = monitor.snapshot()["genai"]

    assert metrics["deterministic_explanations"] == 1
    assert metrics["fallback_explanations"] == 1
    assert metrics["success_rate_pct"] == 0


def test_aggregate_genai_usage():

    monitor = OperationalMonitor()

    for latency in (1000, 2000, 3000):

        monitor.record_explanation({
            "source": "genai",
            "status": "success",
            "latency_ms": latency,
            "prompt_tokens": 300,
            "completion_tokens": 30,
            "total_tokens": 330,
            "neurons": 6.5,
        })

    metrics = monitor.snapshot()["genai"]

    assert metrics["successful_explanations"] == 3
    assert metrics["mean_latency_ms"] == 2000
    assert metrics["p95_latency_ms"] == 3000
    assert metrics["total_tokens"] == 990
    assert metrics["neurons_consumed"] == 19.5


def test_missing_explanation():

    monitor = OperationalMonitor()
    monitor.record_explanation(None)

    assert monitor.snapshot()["genai"][
               "explanation_requests"
           ] == 0
