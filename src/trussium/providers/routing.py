"""Deterministic provider-priority selection and fallback."""

import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass

from opentelemetry import trace

from trussium.observability.logging import get_logger
from trussium.providers.circuit_breaker import CircuitBreaker
from trussium.providers.contracts import Provider, validate_provider_name
from trussium.providers.health import ProviderHealthReporter, ProviderHealthStatus
from trussium.providers.registry import ProviderRegistry
from trussium.runtime import get_execution_context


@dataclass(frozen=True, slots=True)
class RoutingDecision:
    """Immutable metadata for one provider routing attempt."""

    capability: str
    provider: str
    attempt: int
    outcome: str
    failure_class: str | None = None


class ProviderRouter:
    """Select the first registered provider matching a capability."""

    def __init__(
        self,
        registry: ProviderRegistry,
        priority: Sequence[str] = (),
        circuit_breaker: CircuitBreaker | None = None,
        health_reporter: ProviderHealthReporter | None = None,
        decision_handler: Callable[[RoutingDecision], None] | None = None,
        retry_budget: int = 10,
        metrics: object | None = None,
    ) -> None:
        if not registry.sealed:
            raise ValueError("Provider routing requires a sealed registry")
        normalized = tuple(validate_provider_name(name) for name in priority)
        if len(normalized) != len(set(normalized)):
            raise ValueError("Provider routing priorities must be unique")
        if retry_budget < 1:
            raise ValueError("Routing retry budget must be positive")
        self._registry = registry
        self._priority = normalized
        self._circuit_breaker = circuit_breaker
        self._health_reporter = health_reporter
        self._decision_handler = decision_handler
        self._retry_budget = retry_budget
        self._metrics = metrics
        self._logger = get_logger("provider.routing")

    @property
    def priority(self) -> tuple[str, ...]:
        """Return the immutable configured priority order."""
        return self._priority

    def select(self, capability: str) -> Provider | None:
        """Return the highest-priority provider advertising a capability."""
        candidates = self._priority or self._registry.names
        for name in candidates:
            if not self._provider_allowed(name):
                continue
            provider = self._registry.get(name)
            if provider is not None and capability in provider.metadata.capabilities:
                return provider
        return None

    def candidates(self, capability: str) -> tuple[Provider, ...]:
        """Return all capability-compatible providers in deterministic order."""
        names = self._priority or self._registry.names
        return tuple(
            provider
            for name in names
            if self._provider_allowed(name)
            if (provider := self._registry.get(name)) is not None
            and capability in provider.metadata.capabilities
            and (self._circuit_breaker is None or self._circuit_breaker.allow(name))
        )

    @staticmethod
    def _provider_allowed(name: str) -> bool:
        allowed = get_execution_context().allowed_providers
        return not allowed or name in allowed

    async def execute_with_fallback(
        self,
        capability: str,
        operation: Callable[[Provider], Awaitable[object]],
        decision_handler: Callable[[RoutingDecision], None] | None = None,
    ) -> object:
        """Execute against ordered providers, falling back on transient failures."""
        from trussium.providers.retry import ProviderFailureClass, classify_failure

        candidates = (
            await self._healthy_candidates(capability)
            if self._health_reporter is not None
            else self.candidates(capability)
        )
        if not candidates:
            raise LookupError(f"No provider advertises capability '{capability}'")
        transient_failures = 0
        for index, provider in enumerate(candidates):
            attempt = index + 1
            started = time.perf_counter()
            try:
                result = await operation(provider)
                latency_ms = (time.perf_counter() - started) * 1000.0
                if self._circuit_breaker is not None:
                    self._circuit_breaker.record_success(provider.metadata.name)
                self._emit_decision(
                    RoutingDecision(capability, provider.metadata.name, attempt, "success"),
                    decision_handler,
                )
                if self._metrics is not None and hasattr(self._metrics, "record_provider_call"):
                    usage = getattr(result, "usage", None)
                    in_tok = int(getattr(usage, "input_tokens", 0) or 0) if usage else 0
                    out_tok = int(getattr(usage, "output_tokens", 0) or 0) if usage else 0
                    tot_tok = (
                        int(getattr(usage, "total_tokens", in_tok + out_tok) or 0) if usage else 0
                    )
                    self._metrics.record_provider_call(
                        provider=provider.metadata.name,
                        outcome="success",
                        latency_ms=latency_ms,
                        input_tokens=in_tok,
                        output_tokens=out_tok,
                        total_tokens=tot_tok,
                    )
                return result
            except BaseException as error:
                latency_ms = (time.perf_counter() - started) * 1000.0
                failure_class = classify_failure(error)
                outcome = "fallback" if index < len(candidates) - 1 else "failed"
                if self._metrics is not None and hasattr(self._metrics, "record_provider_call"):
                    self._metrics.record_provider_call(
                        provider=provider.metadata.name,
                        outcome=outcome,
                        latency_ms=latency_ms,
                    )
                self._emit_decision(
                    RoutingDecision(
                        capability,
                        provider.metadata.name,
                        attempt,
                        outcome,
                        failure_class.value,
                    ),
                    decision_handler,
                )
                if (
                    failure_class
                    not in {
                        ProviderFailureClass.RATE_LIMITED,
                        ProviderFailureClass.TIMEOUT,
                        ProviderFailureClass.CONNECTION,
                        ProviderFailureClass.UPSTREAM,
                    }
                    or index == len(candidates) - 1
                ):
                    if self._circuit_breaker is not None:
                        self._circuit_breaker.record_failure(provider.metadata.name)
                    raise
                transient_failures += 1
                if transient_failures >= self._retry_budget:
                    raise
                if self._circuit_breaker is not None:
                    self._circuit_breaker.record_failure(provider.metadata.name)
        raise AssertionError("Provider fallback exhausted without a result")

    def _emit_decision(
        self,
        decision: RoutingDecision,
        handler: Callable[[RoutingDecision], None] | None,
    ) -> None:
        span = trace.get_current_span()
        span.set_attribute("trussium.routing.provider", decision.provider)
        span.set_attribute("trussium.routing.capability", decision.capability)
        span.set_attribute("trussium.routing.attempt", decision.attempt)
        span.set_attribute("trussium.routing.outcome", decision.outcome)
        self._logger.info(
            "Provider routing decision",
            extra={
                "event": "provider.routing.decision",
                "capability": decision.capability,
                "provider": decision.provider,
                "routing_attempt": decision.attempt,
                "routing_outcome": decision.outcome,
                **(
                    {"failure_class": decision.failure_class}
                    if decision.failure_class is not None
                    else {}
                ),
            },
        )
        if handler is not None:
            handler(decision)
        elif self._decision_handler is not None:
            self._decision_handler(decision)

    async def _healthy_candidates(self, capability: str) -> tuple[Provider, ...]:
        assert self._health_reporter is not None
        report = await self._health_reporter.report()
        unavailable = {
            item.name
            for item in report.providers
            if item.status is ProviderHealthStatus.UNAVAILABLE
        }
        return tuple(
            provider
            for provider in self.candidates(capability)
            if provider.metadata.name not in unavailable
        )


__all__ = ["ProviderRouter", "RoutingDecision"]
