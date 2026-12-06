"""Offline proof of Core dispatch boundaries, not a single-attempt API contract."""

import asyncio
from collections.abc import AsyncIterator
from typing import NoReturn

import httpx2
import pytest
from fastapi.testclient import TestClient
from openai import AsyncOpenAI

from trussium.app import create_application
from trussium.capabilities import CapabilityExecutionPipeline, CapabilityRegistry
from trussium.capabilities.chat import (
    CHAT_CAPABILITY_NAME,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatMessage,
    ChatRole,
    ChatStreamEvent,
)
from trussium.capabilities.errors import CapabilityErrorCategory, CapabilityExecutionError
from trussium.config import RetrySettings, RoutingSettings, Settings
from trussium.providers import (
    ProviderMetadata,
    ProviderRegistry,
    ProviderRouter,
    RetryPolicy,
    RoutingDecision,
)
from trussium.providers.ollama.chat import OllamaChatCapability
from trussium.providers.openai.chat import OpenAIChatCapability


def _unavailable() -> CapabilityExecutionError:
    return CapabilityExecutionError(
        code="fixture_unavailable",
        message="Synthetic upstream failure.",
        category=CapabilityErrorCategory.UPSTREAM_FAILURE,
    )


class RecordingChat:
    def __init__(self, name: str, seen: list[tuple[str, str]]) -> None:
        self.name = name
        self.seen = seen

    async def complete(self, request: ChatCompletionRequest) -> ChatCompletionResponse:
        self.seen.append((self.name, request.model))
        raise _unavailable()

    def stream(self, request: ChatCompletionRequest) -> AsyncIterator[ChatStreamEvent]:
        raise AssertionError("No streaming or tool dispatch is involved in these proofs")


class RecordingProvider:
    def __init__(self, name: str, seen: list[tuple[str, str]]) -> None:
        self.metadata = ProviderMetadata(
            name=name, version="1.0.0", capabilities=(CHAT_CAPABILITY_NAME,)
        )
        self.capabilities: tuple[object, ...] = (RecordingChat(name, seen),)


@pytest.mark.parametrize("routed", [False, True])
def test_legacy_http_request_can_make_multiple_core_dispatches(routed: bool) -> None:
    calls: list[tuple[str, str]] = []
    settings = Settings(
        retries=RetrySettings(max_attempts=3, base_delay_seconds=0, max_delay_seconds=0),
        routing=RoutingSettings(model_fallbacks={"fixture-a": ("fixture-a", "fixture-b")}),
    )
    app = create_application(
        settings=settings,
        chat_capability=RecordingChat("pipeline", calls),
        provider_registry=(
            ProviderRegistry(
                (RecordingProvider("first", calls), RecordingProvider("second", calls))
            )
            if routed
            else None
        ),
    )
    response = TestClient(app).post(
        "/v1/chat/completions",
        json={"model": "fixture-a", "messages": [{"role": "user", "content": "Fixture only."}]},
    )
    assert response.status_code == 502
    assert response.json()["detail"]["code"] == "fixture_unavailable"
    assert calls == (
        [
            ("first", "fixture-a"),
            ("first", "fixture-b"),
            ("second", "fixture-a"),
            ("second", "fixture-b"),
        ]
        if routed
        else [("pipeline", "fixture-a")] * 3
    )


@pytest.mark.parametrize("routed", [False, True])
def test_existing_core_boundaries_do_not_retry_cancellation(routed: bool) -> None:
    calls = 0

    async def cancel(_: object) -> NoReturn:
        nonlocal calls
        calls += 1
        raise asyncio.CancelledError

    registry = CapabilityRegistry()
    registry.register(CHAT_CAPABILITY_NAME, object())
    registry.seal()
    pipeline = CapabilityExecutionPipeline(registry, retry_policy=RetryPolicy(max_attempts=3))
    provider_registry = ProviderRegistry(
        (RecordingProvider("first", []), RecordingProvider("second", []))
    )
    provider_registry.seal()
    router = ProviderRouter(provider_registry)
    with pytest.raises(asyncio.CancelledError):
        if routed:
            asyncio.run(router.execute_with_fallback(CHAT_CAPABILITY_NAME, cancel))
        else:
            asyncio.run(pipeline.execute(CHAT_CAPABILITY_NAME, cancel))
    assert calls == 1


@pytest.mark.parametrize("routed", [False, True])
def test_single_core_dispatch_limits_exist_but_are_composition_wide(routed: bool) -> None:
    calls = 0
    decisions: list[RoutingDecision] = []

    async def fail(_: object) -> NoReturn:
        nonlocal calls
        calls += 1
        raise _unavailable()

    registry = CapabilityRegistry()
    registry.register(CHAT_CAPABILITY_NAME, object())
    registry.seal()
    pipeline = CapabilityExecutionPipeline(registry, retry_policy=RetryPolicy(max_attempts=1))
    provider_registry = ProviderRegistry(
        (RecordingProvider("first", []), RecordingProvider("second", []))
    )
    provider_registry.seal()
    router = ProviderRouter(provider_registry, retry_budget=1, decision_handler=decisions.append)
    with pytest.raises(CapabilityExecutionError):
        if routed:
            asyncio.run(router.execute_with_fallback(CHAT_CAPABILITY_NAME, fail))
        else:
            asyncio.run(pipeline.execute(CHAT_CAPABILITY_NAME, fail))
    assert calls == 1
    if routed:
        # The existing global budget incorrectly calls this a fallback even though it made no hop.
        assert [(item.provider, item.outcome) for item in decisions] == [("first", "fallback")]


@pytest.mark.parametrize("adapter", [OpenAIChatCapability, OllamaChatCapability])
@pytest.mark.parametrize(("retry_count", "expected"), [(2, 3), (0, 1)])
def test_one_adapter_call_can_send_three_requests_on_retryable_failure(
    adapter: type[OpenAIChatCapability], retry_count: int, expected: int
) -> None:
    sends: list[str] = []

    def respond(request: httpx2.Request) -> httpx2.Response:
        sends.append(request.method)
        return httpx2.Response(
            status_code=503,
            json={"error": {"message": "Synthetic upstream failure."}},
            headers={"retry-after-ms": "1"},
        )

    async def complete() -> None:
        async with (
            httpx2.AsyncClient(transport=httpx2.MockTransport(respond)) as transport,
            AsyncOpenAI(
                api_key="fixture-only",
                base_url="https://dispatch.invalid/v1",
                http_client=transport,
            ) as default_client,
        ):
            client = (
                default_client.with_options(max_retries=0) if retry_count == 0 else default_client
            )
            with pytest.raises(CapabilityExecutionError):
                await adapter(client).complete(
                    ChatCompletionRequest(
                        model="fixture-a",
                        messages=[ChatMessage(role=ChatRole.USER, content="Fixture only.")],
                    )
                )

    asyncio.run(complete())
    assert sends == ["POST"] * expected


def test_zero_sdk_retries_are_not_no_redirects() -> None:
    sends: list[str] = []

    def respond(request: httpx2.Request) -> httpx2.Response:
        sends.append(request.url.path)
        if len(sends) == 1:
            return httpx2.Response(status_code=307, headers={"location": "/another-fixture-path"})
        return httpx2.Response(status_code=503, json={"error": {"message": "Fixture only."}})

    async def complete() -> None:
        async with (
            httpx2.AsyncClient(
                transport=httpx2.MockTransport(respond), follow_redirects=True
            ) as transport,
            AsyncOpenAI(
                api_key="fixture-only",
                base_url="https://dispatch.invalid/v1",
                http_client=transport,
                max_retries=0,
            ) as client,
        ):
            with pytest.raises(CapabilityExecutionError):
                await OpenAIChatCapability(client).complete(
                    ChatCompletionRequest(
                        model="fixture-a",
                        messages=[ChatMessage(role=ChatRole.USER, content="Fixture only.")],
                    )
                )

    asyncio.run(complete())
    assert sends == ["/v1/responses", "/another-fixture-path"]
