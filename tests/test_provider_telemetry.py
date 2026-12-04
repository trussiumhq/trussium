"""Tests for per-provider latency, fallback, and token/cost telemetry."""

from trussium.observability.metrics import RuntimeMetrics


def test_provider_telemetry_snapshot_aggregates_latency_fallbacks_and_tokens() -> None:
    metrics = RuntimeMetrics()
    metrics.record_provider_call(
        provider="openai",
        outcome="fallback",
        latency_ms=42.5,
    )
    metrics.record_provider_call(
        provider="gemini",
        outcome="success",
        latency_ms=120.0,
        input_tokens=100,
        output_tokens=50,
        total_tokens=150,
        estimated_cost_usd=0.00025,
    )
    snap = metrics.provider_telemetry_snapshot()
    totals = snap["totals"]
    assert isinstance(totals, dict)
    assert totals["requests"] == 2
    assert totals["fallbacks"] == 1
    assert totals["total_tokens"] == 150
    assert totals["estimated_cost_usd"] == 0.00025
    providers = snap["providers"]
    assert isinstance(providers, list)
    assert len(providers) == 2
    assert providers[0]["provider"] == "gemini"
    assert providers[0]["avg_latency_ms"] == 120.0
    assert providers[1]["provider"] == "openai"
    assert providers[1]["fallbacks"] == 1
