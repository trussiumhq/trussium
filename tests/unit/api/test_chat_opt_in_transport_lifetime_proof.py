"""Test-only strict built-in transport prototype; not composed into the application."""

import asyncio
import sys
from collections.abc import Awaitable, Callable
from typing import Literal, NoReturn, cast

import anyio
import httpx2
import pytest
from openai import AsyncOpenAI

from trussium.capabilities.chat import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatMessage,
    ChatRole,
)
from trussium.capabilities.errors import CapabilityExecutionError
from trussium.providers.ollama.chat import OllamaChatCapability
from trussium.providers.openai.chat import OpenAIChatCapability

BuiltIn = Literal["openai", "ollama"]
_FIXTURE_URL = "https://lifetime-fixture.invalid/v1"
_FIXTURE_REQUEST = ChatCompletionRequest(
    model="fixture", messages=[ChatMessage(role=ChatRole.USER, content="Synthetic input.")]
)


async def _complete_with_owned_transport(
    provider: BuiltIn,
    request: ChatCompletionRequest,
    *,
    base_url: str,
    api_key: str,
    timeout_seconds: float,
) -> ChatCompletionResponse:
    """Prove one owner, built-in types only; not a production configuration API."""
    adapters: dict[BuiltIn, type[OpenAIChatCapability]] = {
        "openai": OpenAIChatCapability,
        "ollama": OllamaChatCapability,
    }
    adapter = adapters.get(provider)
    if adapter is None or request.stream:
        raise ValueError("This proof supports non-streaming built-in chat only.")

    transport = httpx2.AsyncHTTPTransport(retries=0, trust_env=False)
    http = httpx2.AsyncClient(
        transport=transport, trust_env=False, follow_redirects=False, timeout=timeout_seconds
    )
    try:
        # SDK close also closes the HTTP client. The per-call HTTP owner closes
        # it instead, including if the SDK constructor raises before returning.
        sdk = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout_seconds,
            max_retries=0,
            http_client=http,
        )
        return await adapter(sdk).complete(request)
    finally:
        with anyio.CancelScope(shield=True):
            await http.aclose()


class ClosingMockTransport(httpx2.MockTransport):
    def __init__(
        self,
        response: Callable[[httpx2.Request], httpx2.Response | Awaitable[httpx2.Response]],
    ) -> None:
        self.requests: list[httpx2.Request] = []
        self.closes = 0

        async def record(request: httpx2.Request) -> httpx2.Response:
            self.requests.append(request)
            reply = response(request)
            return reply if isinstance(reply, httpx2.Response) else await reply

        super().__init__(record)

    async def aclose(self) -> None:
        # An actual cancellation checkpoint proves shutdown was shielded.
        await anyio.lowlevel.checkpoint()
        self.closes += 1
        await super().aclose()


@pytest.fixture(autouse=True)
def no_ambient_sdk_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "OPENAI_API_KEY",
        "OPENAI_ADMIN_KEY",
        "OPENAI_ORG_ID",
        "OPENAI_PROJECT_ID",
        "OPENAI_WEBHOOK_SECRET",
        "OPENAI_CUSTOM_HEADERS",
        "OPENAI_BASE_URL",
    ):
        monkeypatch.delenv(name, raising=False)


def _replace_default_transport(
    monkeypatch: pytest.MonkeyPatch, transport: ClosingMockTransport
) -> None:
    def factory(*, retries: int, trust_env: bool) -> ClosingMockTransport:
        assert retries == 0
        assert trust_env is False
        return transport

    monkeypatch.setattr(httpx2, "AsyncHTTPTransport", factory)


async def _fixture_call(provider: BuiltIn = "openai") -> ChatCompletionResponse:
    return await _complete_with_owned_transport(
        provider, _FIXTURE_REQUEST, base_url=_FIXTURE_URL, api_key="fixture-only", timeout_seconds=2
    )


def _fixture_response(status: int) -> httpx2.Response:
    if status == 307:
        return httpx2.Response(status, headers={"Location": "/must-not-be-requested"})
    if status == 503:
        return httpx2.Response(status, json={"error": {"message": "Synthetic upstream failure."}})
    assert status == 200
    return httpx2.Response(
        status,
        json={
            "id": "response-fixture",
            "object": "response",
            "model": "fixture",
            "status": "completed",
            "usage": {"input_tokens": 5, "output_tokens": 2, "total_tokens": 7},
            "output": [
                {
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": "Synthetic answer."}],
                }
            ],
        },
    )


@pytest.mark.parametrize("provider", ["openai", "ollama"])
@pytest.mark.parametrize("status", [200, 307, 503])
def test_fresh_transport_closes_once_after_one_send(
    monkeypatch: pytest.MonkeyPatch, provider: BuiltIn, status: int
) -> None:
    transport = ClosingMockTransport(lambda _: _fixture_response(status))
    _replace_default_transport(monkeypatch, transport)
    if status == 200:
        result = asyncio.run(_fixture_call(provider))
        assert result.provider == provider
        assert result.choices[0].message.content == "Synthetic answer."
        assert result.usage.total_tokens == 7
    else:
        with pytest.raises(CapabilityExecutionError):
            asyncio.run(_fixture_call(provider))
    assert [(req.method, req.url.path) for req in transport.requests] == [("POST", "/v1/responses")]
    assert transport.closes == 1


def test_sdk_copy_closes_shared_legacy_client() -> None:
    transport = ClosingMockTransport(lambda _: _fixture_response(200))

    async def scenario() -> None:
        http = httpx2.AsyncClient(transport=transport)
        legacy = AsyncOpenAI(api_key="fixture-only", base_url=_FIXTURE_URL, http_client=http)
        opt_in_view = legacy.with_options(max_retries=0)
        assert not legacy.is_closed()
        await opt_in_view.close()
        assert legacy.is_closed()
        await legacy.close()

    asyncio.run(scenario())
    assert transport.requests == []
    assert transport.closes == 1


def test_two_opt_in_calls_do_not_share_lifetime_with_legacy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    legacy_transport = ClosingMockTransport(lambda _: _fixture_response(200))
    owned: list[ClosingMockTransport] = []

    def factory(*, retries: int, trust_env: bool) -> ClosingMockTransport:
        assert retries == 0 and not trust_env
        transport = ClosingMockTransport(lambda _: _fixture_response(200))
        owned.append(transport)
        return transport

    monkeypatch.setattr(httpx2, "AsyncHTTPTransport", factory)

    async def scenario() -> None:
        async with httpx2.AsyncClient(transport=legacy_transport) as http:
            legacy = AsyncOpenAI(api_key="fixture-only", base_url=_FIXTURE_URL, http_client=http)
            results = await asyncio.gather(_fixture_call("openai"), _fixture_call("ollama"))
            assert [item.provider for item in results] == ["openai", "ollama"]
            assert not legacy.is_closed()
            assert legacy_transport.closes == 0

    asyncio.run(scenario())
    assert len(owned) == 2 and owned[0] is not owned[1]
    assert [(len(transport.requests), transport.closes) for transport in owned] == [(1, 1), (1, 1)]
    assert legacy_transport.requests == [] and legacy_transport.closes == 1


def test_sdk_ambient_headers_are_not_suppressed_by_transport_trust_env(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAI_CUSTOM_HEADERS", "X-Fixture-Ambient: Synthetic value")
    transport = ClosingMockTransport(lambda _: _fixture_response(200))
    _replace_default_transport(monkeypatch, transport)
    asyncio.run(_fixture_call())
    assert transport.requests[0].headers["X-Fixture-Ambient"] == "Synthetic value"
    assert transport.closes == 1


def test_construction_failure_still_closes_without_sending(monkeypatch: pytest.MonkeyPatch) -> None:
    transport = ClosingMockTransport(lambda _: _fixture_response(200))
    _replace_default_transport(monkeypatch, transport)

    def invalid_sdk(**_: object) -> NoReturn:
        raise ValueError("synthetic SDK construction failure")

    monkeypatch.setattr(sys.modules[__name__], "AsyncOpenAI", invalid_sdk)
    with pytest.raises(ValueError, match="synthetic SDK construction failure"):
        asyncio.run(_fixture_call())
    assert transport.requests == []
    assert transport.closes == 1


def test_cancellation_does_not_resend_or_interrupt_transport_cleanup(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def scenario() -> None:
        started = anyio.Event()

        async def hang(_: httpx2.Request) -> NoReturn:
            started.set()
            await anyio.sleep_forever()
            raise AssertionError("Synthetic completion must be cancelled")

        cancelled = False

        async def call() -> None:
            nonlocal cancelled
            with pytest.raises(asyncio.CancelledError):
                await _fixture_call()
            cancelled = True

        transport = ClosingMockTransport(hang)
        _replace_default_transport(monkeypatch, transport)
        with anyio.fail_after(2):
            async with anyio.create_task_group() as group:
                group.start_soon(call)
                await started.wait()
                group.cancel_scope.cancel()
        assert cancelled
        assert len(transport.requests) == 1
        assert transport.closes == 1

    asyncio.run(scenario())


def test_unknown_adapter_and_streaming_make_no_transport(monkeypatch: pytest.MonkeyPatch) -> None:
    def forbidden_transport(**_: object) -> NoReturn:
        raise AssertionError("Creating transport for an unsupported request is not allowed")

    monkeypatch.setattr(httpx2, "AsyncHTTPTransport", forbidden_transport)
    with pytest.raises(ValueError, match="non-streaming built-in chat only"):
        asyncio.run(_fixture_call(cast(BuiltIn, "custom")))
    with pytest.raises(ValueError, match="non-streaming built-in chat only"):
        asyncio.run(
            _complete_with_owned_transport(
                "openai",
                _FIXTURE_REQUEST.model_copy(update={"stream": True}),
                base_url=_FIXTURE_URL,
                api_key="fixture-only",
                timeout_seconds=2,
            )
        )
