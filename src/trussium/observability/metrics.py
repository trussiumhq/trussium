"""Prometheus-compatible runtime metrics."""

import json
import os
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from prometheus_client import (
    CONTENT_TYPE_LATEST,
    CollectorRegistry,
    Counter,
    Gauge,
    GCCollector,
    Histogram,
    PlatformCollector,
    ProcessCollector,
    generate_latest,
)

METRICS_CONTENT_TYPE: Final = CONTENT_TYPE_LATEST

_REQUEST_DURATION_BUCKETS: Final[tuple[float, ...]] = (
    0.005,
    0.01,
    0.025,
    0.05,
    0.1,
    0.25,
    0.5,
    1.0,
    2.5,
    5.0,
    10.0,
    30.0,
    60.0,
    120.0,
    300.0,
)


_LOCAL_PROVIDERS: Final[frozenset[str]] = frozenset({"ollama", "tei", "local", "vllm"})

# (input_usd_per_1m, output_usd_per_1m)
_MODEL_RATES_PER_1M: Final[dict[str, tuple[float, float]]] = {
    "gemini-3.5-flash-lite": (0.075, 0.30),
    "gemini-2.5-flash-lite": (0.075, 0.30),
    "gemini-2.5-flash": (0.15, 0.60),
    "gemini-2.5-pro": (1.25, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
    "o3-mini": (1.10, 4.40),
}


def _load_model_rates() -> dict[str, tuple[float, float]]:
    rates = dict(_MODEL_RATES_PER_1M)
    raw = os.environ.get("TRUSSIUM_MODEL_PRICING_JSON", "").strip()
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                for key, val in parsed.items():
                    if isinstance(key, str) and isinstance(val, (list, tuple)) and len(val) == 2:
                        rates[key.lower()] = (float(val[0]), float(val[1]))
        except (ValueError, TypeError):
            pass
    return rates


def get_model_rate_per_1m(provider: str, model: str | None) -> tuple[float, float]:
    """Return (input_usd_per_1m, output_usd_per_1m) for provider/model."""
    if provider.lower() in _LOCAL_PROVIDERS:
        return (0.0, 0.0)
    rates = _load_model_rates()
    return rates.get((model or "").lower(), (0.15, 0.60))


def estimate_cost_usd(
    provider: str,
    model: str | None,
    input_tokens: int,
    output_tokens: int,
) -> float:
    """Estimate USD cost for a provider/model call; local providers are $0.00."""
    rate = get_model_rate_per_1m(provider, model)
    in_cost = (max(0, input_tokens) / 1_000_000.0) * rate[0]
    out_cost = (max(0, output_tokens) / 1_000_000.0) * rate[1]
    return round(in_cost + out_cost, 6)


class RuntimeMetrics:
    """Application-scoped runtime metric registry and instruments."""

    def __init__(self) -> None:
        """Create an isolated registry with runtime and process collectors."""
        self.registry = CollectorRegistry()
        GCCollector(registry=self.registry)
        PlatformCollector(registry=self.registry)
        ProcessCollector(registry=self.registry)

        self.http_requests_active = Gauge(
            "trussium_http_requests_active",
            "Number of active Trussium workload HTTP requests.",
            registry=self.registry,
        )
        self.http_requests_total = Counter(
            "trussium_http_requests",
            "Total Trussium workload HTTP requests.",
            labelnames=("method", "outcome", "status_code"),
            registry=self.registry,
        )
        self.http_request_duration_seconds = Histogram(
            "trussium_http_request_duration_seconds",
            "Trussium workload HTTP request duration in seconds.",
            labelnames=("method", "outcome"),
            buckets=_REQUEST_DURATION_BUCKETS,
            registry=self.registry,
        )
        self.routing_decisions_total = Counter(
            "trussium_routing_decisions",
            "Provider routing decisions by outcome.",
            labelnames=("capability", "provider", "outcome"),
            registry=self.registry,
        )
        self.workflow_executions_active = Gauge(
            "trussium_workflow_executions_active",
            "Number of active bounded workflow executions.",
            registry=self.registry,
        )
        self.workflow_executions_total = Counter(
            "trussium_workflow_executions",
            "Completed bounded workflow executions by outcome.",
            labelnames=("outcome",),
            registry=self.registry,
        )
        self.workflow_admission_rejections_total = Counter(
            "trussium_workflow_admission_rejections",
            "Workflow admissions rejected by stable policy code.",
            labelnames=("code",),
            registry=self.registry,
        )
        self.workflow_shutdown_drains_total = Counter(
            "trussium_workflow_shutdown_drains",
            "Workflow shutdown drain outcomes.",
            labelnames=("outcome",),
            registry=self.registry,
        )
        self.tool_authorization_decisions_total = Counter(
            "trussium_tool_authorization_decisions",
            "Tool authorization decisions by bounded outcome.",
            labelnames=("decision",),
            registry=self.registry,
        )
        self.tool_approval_decisions_total = Counter(
            "trussium_tool_approval_decisions",
            "Tool approval decisions by bounded outcome.",
            labelnames=("decision",),
            registry=self.registry,
        )
        self._provider_stats: dict[str, dict[str, float | int]] = {}
        self._daily_stats: dict[str, dict[str, float | int]] = {}
        self._db_path = os.environ.get(
            "TRUSSIUM_TELEMETRY_DB_PATH",
            str(Path.home() / ".trussium" / "telemetry.db"),
        )
        self._init_telemetry_db()
        self._load_telemetry_db()

    def routing_decision(self, *, capability: str, provider: str, outcome: str) -> None:
        """Record one bounded provider routing decision."""
        self.routing_decisions_total.labels(
            capability=capability,
            provider=provider,
            outcome=outcome,
        ).inc()

    def request_started(self) -> None:
        """Record that a workload request became active."""
        self.http_requests_active.inc()

    def request_finished(
        self,
        *,
        method: str,
        outcome: str,
        status_code: int,
        duration_seconds: float,
    ) -> None:
        """Record a terminal workload request result."""
        self.http_requests_active.dec()
        self.http_requests_total.labels(
            method=method,
            outcome=outcome,
            status_code=str(status_code),
        ).inc()
        self.http_request_duration_seconds.labels(
            method=method,
            outcome=outcome,
        ).observe(duration_seconds)

    def workflow_started(self) -> None:
        self.workflow_executions_active.inc()

    def workflow_released(self) -> None:
        self.workflow_executions_active.dec()

    def workflow_finished(self, *, outcome: str) -> None:
        self.workflow_executions_total.labels(outcome=outcome).inc()

    def workflow_admission_rejected(self, *, code: str) -> None:
        self.workflow_admission_rejections_total.labels(code=code).inc()

    def workflow_shutdown_drain(self, *, outcome: str) -> None:
        self.workflow_shutdown_drains_total.labels(outcome=outcome).inc()

    def tool_authorization_decision(self, *, decision: str) -> None:
        self.tool_authorization_decisions_total.labels(decision=decision).inc()

    def tool_approval_decision(self, *, decision: str) -> None:
        self.tool_approval_decisions_total.labels(decision=decision).inc()

    def _init_telemetry_db(self) -> None:
        if not self._db_path or self._db_path == ":memory:":
            return
        try:
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(self._db_path) as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS provider_stats (
                        provider TEXT PRIMARY KEY,
                        requests INTEGER NOT NULL,
                        successes INTEGER NOT NULL,
                        fallbacks INTEGER NOT NULL,
                        failures INTEGER NOT NULL,
                        total_latency_ms REAL NOT NULL,
                        last_latency_ms REAL NOT NULL,
                        input_tokens INTEGER NOT NULL,
                        output_tokens INTEGER NOT NULL,
                        total_tokens INTEGER NOT NULL,
                        estimated_cost_usd REAL NOT NULL,
                        is_local INTEGER NOT NULL
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS daily_stats (
                        day TEXT PRIMARY KEY,
                        requests INTEGER NOT NULL,
                        fallbacks INTEGER NOT NULL,
                        cloud_tokens INTEGER NOT NULL,
                        local_tokens INTEGER NOT NULL,
                        total_tokens INTEGER NOT NULL,
                        estimated_cost_usd REAL NOT NULL
                    )
                    """
                )
        except (sqlite3.Error, OSError):
            self._db_path = ":memory:"

    def _load_telemetry_db(self) -> None:
        if not self._db_path or self._db_path == ":memory:":
            return
        try:
            with sqlite3.connect(self._db_path) as conn:
                for row in conn.execute(
                    "SELECT provider, requests, successes, fallbacks, failures, total_latency_ms, "
                    "last_latency_ms, input_tokens, output_tokens, total_tokens, "
                    "estimated_cost_usd, is_local FROM provider_stats"
                ):
                    self._provider_stats[str(row[0])] = {
                        "requests": int(row[1]),
                        "successes": int(row[2]),
                        "fallbacks": int(row[3]),
                        "failures": int(row[4]),
                        "total_latency_ms": float(row[5]),
                        "last_latency_ms": float(row[6]),
                        "input_tokens": int(row[7]),
                        "output_tokens": int(row[8]),
                        "total_tokens": int(row[9]),
                        "estimated_cost_usd": float(row[10]),
                        "is_local": int(row[11]),
                    }
                for row in conn.execute(
                    "SELECT day, requests, fallbacks, cloud_tokens, local_tokens, "
                    "total_tokens, estimated_cost_usd FROM daily_stats"
                ):
                    self._daily_stats[str(row[0])] = {
                        "requests": int(row[1]),
                        "fallbacks": int(row[2]),
                        "cloud_tokens": int(row[3]),
                        "local_tokens": int(row[4]),
                        "total_tokens": int(row[5]),
                        "estimated_cost_usd": float(row[6]),
                    }
        except (sqlite3.Error, OSError):
            self._db_path = ":memory:"

    def _save_telemetry_row(self, provider: str, day_key: str) -> None:
        if not self._db_path or self._db_path == ":memory:":
            return
        try:
            p = self._provider_stats[provider]
            d = self._daily_stats[day_key]
            with sqlite3.connect(self._db_path) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO provider_stats "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        provider,
                        int(p["requests"]),
                        int(p["successes"]),
                        int(p["fallbacks"]),
                        int(p["failures"]),
                        float(p["total_latency_ms"]),
                        float(p["last_latency_ms"]),
                        int(p["input_tokens"]),
                        int(p["output_tokens"]),
                        int(p["total_tokens"]),
                        float(p["estimated_cost_usd"]),
                        int(p["is_local"]),
                    ),
                )
                conn.execute(
                    """
                    INSERT OR REPLACE INTO daily_stats VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        day_key,
                        int(d["requests"]),
                        int(d["fallbacks"]),
                        int(d["cloud_tokens"]),
                        int(d["local_tokens"]),
                        int(d["total_tokens"]),
                        float(d["estimated_cost_usd"]),
                    ),
                )
        except (sqlite3.Error, OSError):
            self._db_path = ":memory:"

    def record_provider_call(
        self,
        *,
        provider: str,
        outcome: str,
        latency_ms: float,
        model: str | None = None,
        input_tokens: int = 0,
        output_tokens: int = 0,
        total_tokens: int = 0,
        estimated_cost_usd: float = 0.0,
    ) -> None:
        """Record per-provider latency, fallback/outcome counts, and token/cost usage."""
        resolved_cost = (
            estimated_cost_usd
            if estimated_cost_usd > 0.0
            else estimate_cost_usd(provider, model, input_tokens, output_tokens)
        )
        is_local = provider.lower() in _LOCAL_PROVIDERS
        tok_total = max(0, total_tokens) or (max(0, input_tokens) + max(0, output_tokens))
        entry = self._provider_stats.setdefault(
            provider,
            {
                "requests": 0,
                "successes": 0,
                "fallbacks": 0,
                "failures": 0,
                "total_latency_ms": 0.0,
                "last_latency_ms": 0.0,
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "estimated_cost_usd": 0.0,
                "is_local": 1 if is_local else 0,
            },
        )
        entry["requests"] = int(entry["requests"]) + 1
        if outcome == "success":
            entry["successes"] = int(entry["successes"]) + 1
        elif outcome == "fallback":
            entry["fallbacks"] = int(entry["fallbacks"]) + 1
        else:
            entry["failures"] = int(entry["failures"]) + 1
        entry["total_latency_ms"] = float(entry["total_latency_ms"]) + max(0.0, latency_ms)
        entry["last_latency_ms"] = round(max(0.0, latency_ms), 2)
        entry["input_tokens"] = int(entry["input_tokens"]) + max(0, input_tokens)
        entry["output_tokens"] = int(entry["output_tokens"]) + max(0, output_tokens)
        entry["total_tokens"] = int(entry["total_tokens"]) + tok_total
        entry["estimated_cost_usd"] = round(
            float(entry["estimated_cost_usd"]) + max(0.0, resolved_cost), 6
        )

        day_key = datetime.now(UTC).strftime("%Y-%m-%d")
        day_entry = self._daily_stats.setdefault(
            day_key,
            {
                "requests": 0,
                "fallbacks": 0,
                "cloud_tokens": 0,
                "local_tokens": 0,
                "total_tokens": 0,
                "estimated_cost_usd": 0.0,
            },
        )
        day_entry["requests"] = int(day_entry["requests"]) + 1
        if outcome == "fallback":
            day_entry["fallbacks"] = int(day_entry["fallbacks"]) + 1
        if is_local:
            day_entry["local_tokens"] = int(day_entry["local_tokens"]) + tok_total
        else:
            day_entry["cloud_tokens"] = int(day_entry["cloud_tokens"]) + tok_total
        day_entry["total_tokens"] = int(day_entry["total_tokens"]) + tok_total
        day_entry["estimated_cost_usd"] = round(
            float(day_entry["estimated_cost_usd"]) + max(0.0, resolved_cost), 6
        )
        self._save_telemetry_row(provider, day_key)

    def provider_telemetry_snapshot(self) -> dict[str, object]:
        """Return a JSON summary of per-provider latency, fallbacks, and tokens."""
        providers: list[dict[str, object]] = []
        total_requests = 0
        total_fallbacks = 0
        total_tokens = 0
        cloud_tokens = 0
        local_tokens = 0
        total_cost_usd = 0.0
        for name, stats in sorted(self._provider_stats.items()):
            reqs = int(stats["requests"])
            avg_latency = round(float(stats["total_latency_ms"]) / reqs, 2) if reqs > 0 else 0.0
            is_local = bool(stats.get("is_local", 0))
            toks = int(stats["total_tokens"])
            total_requests += reqs
            total_fallbacks += int(stats["fallbacks"])
            total_tokens += toks
            if is_local:
                local_tokens += toks
            else:
                cloud_tokens += toks
            total_cost_usd += float(stats["estimated_cost_usd"])
            providers.append(
                {
                    "provider": name,
                    "is_local": is_local,
                    "requests": reqs,
                    "successes": int(stats["successes"]),
                    "fallbacks": int(stats["fallbacks"]),
                    "failures": int(stats["failures"]),
                    "avg_latency_ms": avg_latency,
                    "last_latency_ms": float(stats["last_latency_ms"]),
                    "input_tokens": int(stats["input_tokens"]),
                    "output_tokens": int(stats["output_tokens"]),
                    "total_tokens": toks,
                    "estimated_cost_usd": float(stats["estimated_cost_usd"]),
                }
            )
        daily_history = [
            {
                "date": day,
                "requests": int(d["requests"]),
                "fallbacks": int(d["fallbacks"]),
                "cloud_tokens": int(d["cloud_tokens"]),
                "local_tokens": int(d["local_tokens"]),
                "total_tokens": int(d["total_tokens"]),
                "estimated_cost_usd": float(d["estimated_cost_usd"]),
            }
            for day, d in sorted(self._daily_stats.items())[-90:]
        ]
        return {
            "providers": providers,
            "totals": {
                "requests": total_requests,
                "fallbacks": total_fallbacks,
                "total_tokens": total_tokens,
                "cloud_tokens": cloud_tokens,
                "local_tokens": local_tokens,
                "estimated_cost_usd": round(total_cost_usd, 6),
            },
            "daily_history": daily_history,
            "applied_rates": {
                k: {"input_per_1m": v[0], "output_per_1m": v[1]}
                for k, v in sorted(_load_model_rates().items())
            },
        }

    def render(self) -> bytes:
        """Render the registry in Prometheus text exposition format."""
        return generate_latest(self.registry)
