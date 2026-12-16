from __future__ import annotations

import asyncio
from pathlib import Path

import httpx

from trussium.runtime.usage_export import UsageEventOutbox, UsageEventPublisher


def test_usage_outbox_survives_restart_and_retries(tmp_path: Path) -> None:
    path = tmp_path / "usage-outbox.sqlite"
    outbox = UsageEventOutbox(str(path))
    event_id = outbox.enqueue(
        provider="gemini",
        model="flash-lite",
        outcome="success",
        token_provenance="reported",
        input_tokens=5,
        output_tokens=3,
        total_tokens=8,
    )
    outbox.retry(event_id, attempts=0, now=100.0)

    reopened = UsageEventOutbox(str(path))
    assert reopened.next_pending(now=100.5) is None
    pending = reopened.next_pending(now=103.0)
    assert pending is not None
    assert pending[0] == event_id
    assert '"totalTokens":8' in pending[1]
    assert pending[2] == 1
    reopened.delivered(event_id)
    assert reopened.pending_count() == 0


def test_unknown_usage_never_claims_zero_tokens(tmp_path: Path) -> None:
    outbox = UsageEventOutbox(str(tmp_path / "usage.sqlite"))
    outbox.enqueue(
        provider="ollama",
        model="local-model",
        outcome="success",
        token_provenance="unknown",
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
    )
    pending = outbox.next_pending()
    assert pending is not None
    assert '"tokenProvenance":"unknown"' in pending[1]
    assert "inputTokens" not in pending[1]
    assert "outputTokens" not in pending[1]
    assert "totalTokens" not in pending[1]


def test_publisher_sends_metadata_only_event_and_acknowledges(tmp_path: Path) -> None:
    outbox = UsageEventOutbox(str(tmp_path / "usage.sqlite"))
    event_id = outbox.enqueue(
        provider="gemini",
        model="flash-lite",
        outcome="success",
        token_provenance="reported",
        input_tokens=5,
        output_tokens=3,
        total_tokens=8,
    )
    requests: list[httpx.Request] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(202)

    async def token_provider(audience: str) -> str:
        assert audience == "https://api.example.test"
        return "short-lived-workload-token"

    async def run_once() -> None:
        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        publisher = UsageEventPublisher(
            outbox,
            endpoint="https://api.example.test/internal/v1/usage-events",
            audience="https://api.example.test",
            client=client,
            token_provider=token_provider,
        )
        task = asyncio.create_task(publisher.run())
        for _ in range(50):
            if outbox.pending_count() == 0:
                break
            await asyncio.sleep(0.01)
        await publisher.stop()
        await task
        await client.aclose()

    asyncio.run(run_once())
    assert outbox.pending_count() == 0
    assert len(requests) == 1
    assert requests[0].headers["Authorization"] == "Bearer short-lived-workload-token"
    assert requests[0].url.path == "/internal/v1/usage-events"
    assert b"prompt" not in requests[0].content
    assert event_id.encode() in requests[0].content


def test_publisher_retains_event_when_workload_identity_fails(tmp_path: Path) -> None:
    outbox = UsageEventOutbox(str(tmp_path / "usage.sqlite"))
    event_id = outbox.enqueue(
        provider="gemini",
        model="flash-lite",
        outcome="success",
        token_provenance="unknown",
    )

    async def token_provider(_: str) -> str:
        raise httpx.ConnectError("metadata identity service unavailable")

    async def run_until_retry() -> None:
        async with httpx.AsyncClient() as client:
            publisher = UsageEventPublisher(
                outbox,
                endpoint="https://api.example.test/internal/v1/usage-events",
                audience="https://api.example.test",
                client=client,
                token_provider=token_provider,
            )
            task = asyncio.create_task(publisher.run())
            try:
                for _ in range(100):
                    pending = outbox.next_pending(now=1e20)
                    if pending is not None and pending[2] > 0:
                        return
                    await asyncio.sleep(0.01)
                raise AssertionError("publisher did not retry after identity failure")
            finally:
                await publisher.stop()
                await task

    asyncio.run(run_until_retry())
    pending = outbox.next_pending(now=1e20)
    assert pending is not None
    assert pending[0] == event_id
    assert pending[2] == 1


def test_publisher_retries_unauthorized_api_response(tmp_path: Path) -> None:
    outbox = UsageEventOutbox(str(tmp_path / "usage.sqlite"))
    event_id = outbox.enqueue(
        provider="gemini",
        model="flash-lite",
        outcome="success",
        token_provenance="unknown",
    )
    requests: list[httpx.Request] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(401)

    async def token_provider(_: str) -> str:
        return "expired-workload-token"

    async def run_until_retry() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            publisher = UsageEventPublisher(
                outbox,
                endpoint="https://api.example.test/internal/v1/usage-events",
                audience="https://api.example.test",
                client=client,
                token_provider=token_provider,
            )
            task = asyncio.create_task(publisher.run())
            try:
                for _ in range(100):
                    pending = outbox.next_pending(now=1e20)
                    if pending is not None and pending[2] > 0:
                        return
                    await asyncio.sleep(0.01)
                raise AssertionError("publisher did not retry after an unauthorized response")
            finally:
                await publisher.stop()
                await task

    asyncio.run(run_until_retry())
    pending = outbox.next_pending(now=1e20)
    assert pending is not None
    assert pending[0] == event_id
    assert pending[2] == 1
    assert len(requests) == 1
