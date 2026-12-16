"""Bounded process-local usage metering and token accounting."""

from collections.abc import Mapping
from contextlib import suppress
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal, Protocol

from trussium.runtime.context import get_execution_context

UsageSource = Literal["reported", "estimated", "unknown"]


@dataclass(frozen=True, slots=True)
class UsageSnapshot:
    """Aggregated usage for one identity bucket."""

    requests: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    reported_requests: int = 0
    estimated_requests: int = 0
    unknown_requests: int = 0
    unknown_usage_requests: int = 0


class UsageQuotaExceededError(Exception):
    """Raised when an identity would exceed its configured usage quota."""


class UsageExporter(Protocol):
    """Provider-neutral sink for bounded usage snapshots."""

    def export(self, snapshot: Mapping[str, UsageSnapshot]) -> None:
        """Consume one immutable usage snapshot."""


class UsageMeter:
    """Keep bounded process-local request and token aggregates."""

    def __init__(
        self,
        *,
        max_identities: int = 10_000,
        max_requests: int = 0,
        max_tokens: int = 0,
        exporter: UsageExporter | None = None,
    ) -> None:
        self._max_identities = max_identities
        self._max_requests = max_requests
        self._max_tokens = max_tokens
        self._exporter = exporter
        self._usage: dict[str, UsageSnapshot] = {}

    def request_allowed(self) -> bool:
        """Return whether one more request fits the configured request quota."""
        if self._max_requests <= 0:
            return True
        current = self._usage.get(self._identity_key(), UsageSnapshot())
        return current.requests < self._max_requests

    def record(
        self,
        *,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        total_tokens: int | None = None,
        usage_source: UsageSource | None = None,
    ) -> None:
        """Record a request and known token usage in the active identity scope."""
        if usage_source is None:
            usage_source = "reported" if total_tokens is not None else "unknown"
        if usage_source not in {"reported", "estimated", "unknown"}:
            raise ValueError("usage_source must be reported, estimated, or unknown")
        if usage_source == "unknown":
            input_tokens = output_tokens = total_tokens = None
        key = self._identity_key()
        if key not in self._usage and len(self._usage) >= self._max_identities:
            return
        previous = self._usage.get(key, UsageSnapshot())
        reported_total = total_tokens or 0
        quota_exceeded = (
            self._max_tokens > 0 and previous.total_tokens + reported_total > self._max_tokens
        )
        self._usage[key] = UsageSnapshot(
            requests=previous.requests + 1,
            input_tokens=previous.input_tokens + (input_tokens or 0),
            output_tokens=previous.output_tokens + (output_tokens or 0),
            total_tokens=previous.total_tokens + reported_total,
            reported_requests=previous.reported_requests + (usage_source == "reported"),
            estimated_requests=previous.estimated_requests + (usage_source == "estimated"),
            unknown_requests=previous.unknown_requests + (usage_source == "unknown"),
            unknown_usage_requests=previous.unknown_usage_requests + int(total_tokens is None),
        )
        if self._exporter is not None:
            with suppress(Exception):
                self._exporter.export(MappingProxyType(dict(self._usage)))
                # Export integrations are operationally optional and must not
                # affect provider execution or request completion.
        if quota_exceeded:
            # The provider has already performed the work; retain actual usage
            # for accounting even when the caller must be told the quota was
            # exceeded.
            raise UsageQuotaExceededError("Token usage quota exceeded")

    def snapshot(self) -> dict[str, UsageSnapshot]:
        """Return a copy of all bounded usage aggregates."""
        return dict(self._usage)

    @staticmethod
    def _identity_key() -> str:
        context = get_execution_context()
        return ":".join(
            value or "-"
            for value in (context.tenant_id, context.project_id, context.application_id)
        )
