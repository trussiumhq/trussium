"""Tests for Gemini provider configuration in app bootstrap."""

from __future__ import annotations

import importlib
from typing import Any

import pytest

from trussium.app.bootstrap import (
    create_chat_capability_from_environment,
    create_embeddings_capability_from_environment,
    create_provider_health_check_from_environment,
)
from trussium.config.settings import ProviderName, ProviderSettings, ReadinessSettings


def test_gemini_provider_resolves_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
    cap = create_chat_capability_from_environment(
        provider=ProviderSettings(name=ProviderName.GEMINI),
    )
    assert cap is not None
    assert (
        create_embeddings_capability_from_environment(
            provider=ProviderSettings(name=ProviderName.GEMINI),
        )
        is None
    )
    assert (
        create_provider_health_check_from_environment(
            provider=ProviderSettings(name=ProviderName.GEMINI),
            readiness=ReadinessSettings(dependency_checks_enabled=True),
        )
        is None
    )


def test_gemini_provider_returns_none_without_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    cap = create_chat_capability_from_environment(
        provider=ProviderSettings(name=ProviderName.GEMINI),
    )
    assert cap is None


def test_gemini_provider_raises_clear_error_when_plugin_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")

    def fake_import_module(name: str, package: str | None = None) -> Any:
        raise ImportError("no module")

    monkeypatch.setattr(importlib, "import_module", fake_import_module)
    with pytest.raises(RuntimeError, match="trussium-provider-gemini"):
        create_chat_capability_from_environment(
            provider=ProviderSettings(name=ProviderName.GEMINI),
        )
