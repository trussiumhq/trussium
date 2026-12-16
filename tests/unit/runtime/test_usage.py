from collections.abc import Mapping

import pytest

from trussium.runtime import (
    ExecutionContext,
    UsageMeter,
    UsageQuotaExceededError,
    UsageSnapshot,
    reset_execution_context,
    set_execution_context,
)


def test_usage_meter_aggregates_tokens_by_identity() -> None:
    meter = UsageMeter(max_identities=2)
    token = set_execution_context(
        ExecutionContext(tenant_id="tenant-1", project_id="project-1", application_id="app-1")
    )
    try:
        meter.record(input_tokens=2, output_tokens=3, total_tokens=5, usage_source="reported")
        meter.record(usage_source="unknown")
    finally:
        reset_execution_context(token)

    snapshot = meter.snapshot()["tenant-1:project-1:app-1"]
    assert snapshot.requests == 2
    assert snapshot.unknown_usage_requests == 1
    assert snapshot.input_tokens == 2
    assert snapshot.output_tokens == 3
    assert snapshot.total_tokens == 5
    assert snapshot.reported_requests == 1
    assert snapshot.unknown_requests == 1
    assert snapshot.estimated_requests == 0


def test_usage_meter_tracks_estimates_and_does_not_treat_unknown_as_zero_tokens() -> None:
    meter = UsageMeter()
    meter.record(input_tokens=4, output_tokens=3, total_tokens=7, usage_source="estimated")
    meter.record(input_tokens=100, output_tokens=50, total_tokens=150, usage_source="unknown")

    snapshot = meter.snapshot()["-:-:-"]
    assert snapshot.requests == 2
    assert snapshot.input_tokens == 4
    assert snapshot.output_tokens == 3
    assert snapshot.total_tokens == 7
    assert snapshot.estimated_requests == 1
    assert snapshot.unknown_requests == 1


def test_usage_meter_rejects_invalid_provenance() -> None:
    meter = UsageMeter()
    with pytest.raises(ValueError, match="usage_source"):
        meter.record(usage_source="guessed")  # type: ignore[arg-type]


def test_usage_meter_bounds_identity_cardinality() -> None:
    meter = UsageMeter(max_identities=1)
    token = set_execution_context(ExecutionContext(tenant_id="tenant-1"))
    try:
        meter.record()
    finally:
        reset_execution_context(token)
    token = set_execution_context(ExecutionContext(tenant_id="tenant-2"))
    try:
        meter.record()
    finally:
        reset_execution_context(token)

    assert set(meter.snapshot()) == {"tenant-1:-:-"}


def test_usage_meter_enforces_token_quota() -> None:
    meter = UsageMeter(max_tokens=10)
    meter.record(input_tokens=4, output_tokens=5, total_tokens=9, usage_source="reported")
    with pytest.raises(UsageQuotaExceededError):
        meter.record(total_tokens=2, usage_source="reported")
    snapshot = meter.snapshot()["-:-:-"]
    assert snapshot.requests == 2
    assert snapshot.total_tokens == 11
    assert snapshot.reported_requests == 2
    assert snapshot.unknown_requests == 0
    assert snapshot.unknown_usage_requests == 0


def test_usage_meter_distinguishes_unknown_usage_from_zero_tokens() -> None:
    meter = UsageMeter()
    meter.record(total_tokens=0)
    meter.record()

    snapshot = meter.snapshot()["-:-:-"]
    assert snapshot.requests == 2
    assert snapshot.total_tokens == 0
    assert snapshot.unknown_usage_requests == 1
    assert snapshot.reported_requests == 1
    assert snapshot.unknown_requests == 1


def test_usage_exporter_receives_immutable_snapshots_and_failures_are_isolated() -> None:
    class Exporter:
        def __init__(self) -> None:
            self.snapshots: list[Mapping[str, UsageSnapshot]] = []

        def export(self, snapshot: Mapping[str, UsageSnapshot]) -> None:
            self.snapshots.append(snapshot)
            if len(self.snapshots) == 2:
                raise RuntimeError("export unavailable")

    exporter = Exporter()
    meter = UsageMeter(exporter=exporter)
    meter.record()
    meter.record()

    assert len(exporter.snapshots) == 2
    assert dict(exporter.snapshots[0]) == {
        "-:-:-": UsageSnapshot(
            requests=1,
            unknown_requests=1,
            unknown_usage_requests=1,
        )
    }
