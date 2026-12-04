"""Prometheus-compatible runtime metrics."""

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

    def record_provider_call(
        self,
        *,
        provider: str,
        outcome: str,
        latency_ms: float,
        input_tokens: int = 0,
        output_tokens: int = 0,
        total_tokens: int = 0,
        estimated_cost_usd: float = 0.0,
    ) -> None:
        """Record per-provider latency, fallback/outcome counts, and token/cost usage."""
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
        entry["total_tokens"] = int(entry["total_tokens"]) + max(0, total_tokens)
        entry["estimated_cost_usd"] = round(
            float(entry["estimated_cost_usd"]) + max(0.0, estimated_cost_usd), 6
        )

    def provider_telemetry_snapshot(self) -> dict[str, object]:
        """Return a JSON summary of per-provider latency, fallbacks, and tokens."""
        providers: list[dict[str, object]] = []
        total_requests = 0
        total_fallbacks = 0
        total_tokens = 0
        total_cost_usd = 0.0
        for name, stats in sorted(self._provider_stats.items()):
            reqs = int(stats["requests"])
            avg_latency = round(float(stats["total_latency_ms"]) / reqs, 2) if reqs > 0 else 0.0
            total_requests += reqs
            total_fallbacks += int(stats["fallbacks"])
            total_tokens += int(stats["total_tokens"])
            total_cost_usd += float(stats["estimated_cost_usd"])
            providers.append(
                {
                    "provider": name,
                    "requests": reqs,
                    "successes": int(stats["successes"]),
                    "fallbacks": int(stats["fallbacks"]),
                    "failures": int(stats["failures"]),
                    "avg_latency_ms": avg_latency,
                    "last_latency_ms": float(stats["last_latency_ms"]),
                    "input_tokens": int(stats["input_tokens"]),
                    "output_tokens": int(stats["output_tokens"]),
                    "total_tokens": int(stats["total_tokens"]),
                    "estimated_cost_usd": float(stats["estimated_cost_usd"]),
                }
            )
        return {
            "providers": providers,
            "totals": {
                "requests": total_requests,
                "fallbacks": total_fallbacks,
                "total_tokens": total_tokens,
                "estimated_cost_usd": round(total_cost_usd, 6),
            },
        }

    def render(self) -> bytes:
        """Render the registry in Prometheus text exposition format."""
        return generate_latest(self.registry)
