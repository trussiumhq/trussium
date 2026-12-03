"""Tests for ProviderName.AUTO multi-provider routing in runtime bootstrap."""

from __future__ import annotations

import asyncio
import sys
from collections.abc import AsyncIterator
from types import SimpleNamespace

import pytest

from trussium.app.bootstrap import create_chat_capability_from_environment
from trussium.capabilities.chat.models import (
    ChatCompletionChoice,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatMessage,
    ChatRole,
    ChatStreamEvent,
    FinishReason,
    TokenUsage,
)
from trussium.config.settings import ProviderName, ProviderSettings


class _StubGeminiCapability:
    provider_name = "gemini"

    def __init__(self, *, api_key: str, base_url: str | None = None) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self.models_seen: list[str] = []

    async def complete(self, request: ChatCompletionRequest) -> ChatCompletionResponse:
        self.models_seen.append(request.model)
        return ChatCompletionResponse(
            id="gem-1",
            provider="gemini",
            model=request.model,
            choices=[
                ChatCompletionChoice(
                    index=0,
                    message=ChatMessage(role=ChatRole.ASSISTANT, content="from-gemini"),
                    finish_reason=FinishReason.STOP,
                )
            ],
            usage=TokenUsage(input_tokens=1, output_tokens=1, total_tokens=2),
        )

    async def stream(self, request: ChatCompletionRequest) -> AsyncIterator[ChatStreamEvent]:
        for _ in ():  # pragma: no cover
            yield request  # type: ignore[misc]


def test_auto_provider_routes_gemini_and_ollama_models(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    created: list[_StubGeminiCapability] = []

    def _factory(*, api_key: str, base_url: str | None = None) -> _StubGeminiCapability:
        inst = _StubGeminiCapability(api_key=api_key, base_url=base_url)
        created.append(inst)
        return inst

    monkeypatch.setenv("GEMINI_API_KEY", "test-gem-key")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setitem(
        sys.modules,
        "trussium_provider_gemini",
        SimpleNamespace(GeminiChatCapability=_factory),
    )

    cap = create_chat_capability_from_environment(provider=ProviderSettings(name=ProviderName.AUTO))
    assert cap is not None
    assert len(created) == 1

    # Routes gemini-* directly to Gemini
    resp = asyncio.run(
        cap.complete(
            ChatCompletionRequest(
                model="gemini-3.5-flash-lite",
                messages=[ChatMessage(role=ChatRole.USER, content="hi")],
            )
        )
    )
    assert resp.choices[0].message.content == "from-gemini"
    assert created[0].models_seen[-1] == "gemini-3.5-flash-lite"

    # Routes gemini/<model> stripping the prefix
    resp2 = asyncio.run(
        cap.complete(
            ChatCompletionRequest(
                model="gemini/gemini-2.5-flash",
                messages=[ChatMessage(role=ChatRole.USER, content="hi")],
            )
        )
    )
    assert resp2.model == "gemini-2.5-flash"
    assert created[0].models_seen[-1] == "gemini-2.5-flash"

    # Non-gemini model selects Ollama provider
    selected, routed = cap._select(  # type: ignore[attr-defined]
        ChatCompletionRequest(
            model="qwen2.5-coder:7b",
            messages=[ChatMessage(role=ChatRole.USER, content="hi")],
        )
    )
    assert routed.model == "qwen2.5-coder:7b"
    assert selected is cap._providers[ProviderName.OLLAMA]  # type: ignore[attr-defined]

    # Explicit ollama/ prefix strips prefix
    selected2, routed2 = cap._select(  # type: ignore[attr-defined]
        ChatCompletionRequest(
            model="ollama/gemini-style-local",
            messages=[ChatMessage(role=ChatRole.USER, content="hi")],
        )
    )
    assert routed2.model == "gemini-style-local"
    assert selected2 is cap._providers[ProviderName.OLLAMA]  # type: ignore[attr-defined]
