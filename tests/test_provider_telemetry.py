"""Tests for per-provider latency, fallback, pricing, and daily history telemetry."""

from pathlib import Path

import pytest

from trussium.observability.metrics import RuntimeMetrics


def test_provider_telemetry_snapshot_aggregates_latency_fallbacks_and_tokens(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TRUSSIUM_TELEMETRY_DB_PATH", ":memory:")
    metrics = RuntimeMetrics()
    metrics.record_provider_call(
        provider="ollama",
        outcome="success",
        latency_ms=42.5,
        input_tokens=200,
        output_tokens=100,
        total_tokens=300,
    )
    metrics.record_provider_call(
        provider="gemini",
        model="gemini-3.5-flash-lite",
        outcome="success",
        latency_ms=120.0,
        input_tokens=1_000_000,
        output_tokens=1_000_000,
        total_tokens=2_000_000,
    )
    snap = metrics.provider_telemetry_snapshot()
    totals = snap["totals"]
    assert isinstance(totals, dict)
    assert totals["requests"] == 2
    assert totals["fallbacks"] == 0
    assert totals["total_tokens"] == 2_000_300
    assert totals["cloud_tokens"] == 2_000_000
    assert totals["local_tokens"] == 300
    assert totals["estimated_cost_usd"] == 0.375

    providers = snap["providers"]
    assert isinstance(providers, list)
    assert len(providers) == 2
    assert providers[0]["provider"] == "gemini"
    assert providers[0]["is_local"] is False
    assert providers[1]["provider"] == "ollama"
    assert providers[1]["is_local"] is True
    assert providers[1]["estimated_cost_usd"] == 0.0

    history = snap["daily_history"]
    assert isinstance(history, list)
    assert len(history) == 1
    assert history[0]["cloud_tokens"] == 2_000_000
    assert history[0]["local_tokens"] == 300


def test_external_pricing_and_sqlite_persistence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_file = tmp_path / "telemetry.db"
    monkeypatch.setenv("TRUSSIUM_TELEMETRY_DB_PATH", str(db_file))
    monkeypatch.setenv("TRUSSIUM_MODEL_PRICING_JSON", '{"custom-model": [2.0, 4.0]}')

    m1 = RuntimeMetrics()
    m1.record_provider_call(
        provider="openai",
        model="custom-model",
        outcome="success",
        latency_ms=50.0,
        input_tokens=500_000,
        output_tokens=250_000,
        total_tokens=750_000,
    )
    # Simulate runtime restart by creating a new RuntimeMetrics instance
    m2 = RuntimeMetrics()
    snap = m2.provider_telemetry_snapshot()
    totals = snap["totals"]
    assert isinstance(totals, dict)
    assert totals["requests"] == 1
    assert totals["total_tokens"] == 750_000
    assert totals["estimated_cost_usd"] == 2.0
    applied = snap["applied_rates"]
    assert isinstance(applied, dict)
    assert applied["custom-model"] == {"input_per_1m": 2.0, "output_per_1m": 4.0}
