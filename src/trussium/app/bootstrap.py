"""Runtime dependency bootstrap."""

import importlib
import os
from typing import Final, cast

import httpx
from openai import AsyncOpenAI
from opentelemetry.trace import Tracer

from trussium.capabilities.batches import BatchCapability
from trussium.capabilities.chat import ChatCapability
from trussium.capabilities.embeddings import EmbeddingsCapability
from trussium.capabilities.images import ImageGenerationCapability
from trussium.capabilities.moderation import ModerationCapability
from trussium.capabilities.reranking import RerankingCapability
from trussium.capabilities.speech import SpeechCapability
from trussium.capabilities.transcription import TranscriptionCapability
from trussium.capabilities.videos import VideoCapability
from trussium.config.settings import (
    ProviderName,
    ProviderSettings,
    ReadinessSettings,
    RerankingSettings,
    TimeoutSettings,
)
from trussium.observability import LoggingProviderChatCapability
from trussium.providers.ollama import OllamaChatCapability
from trussium.providers.openai import (
    OpenAIBatchCapability,
    OpenAIChatCapability,
    OpenAICompatibleProviderHealthCheck,
    OpenAIEmbeddingsCapability,
    OpenAIImageGenerationCapability,
    OpenAIModerationCapability,
    OpenAISpeechCapability,
    OpenAITranscriptionCapability,
    OpenAIVideoCapability,
)
from trussium.providers.tei import TEIRerankingCapability
from trussium.runtime import (
    DependencyFailureReason,
    DependencyHealthCheck,
    TimeoutChatCapability,
    UnavailableDependencyHealthCheck,
)

OLLAMA_DEFAULT_BASE_URL: Final = "http://127.0.0.1:11434/v1"
OLLAMA_DEFAULT_API_KEY: Final = "ollama"


def create_chat_capability_from_environment(
    *,
    provider: ProviderSettings | None = None,
    timeouts: TimeoutSettings | None = None,
    tracer: Tracer | None = None,
) -> ChatCapability | None:
    """Create the configured runtime chat capability.

    Args:
        provider: Optional provider configuration.
        timeouts: Optional provider timeout configuration.
        tracer: Optional application-owned OpenTelemetry tracer.

    Returns:
        The configured provider capability, or ``None`` when OpenAI is
        selected without a credential.
    """
    resolved_provider = provider or ProviderSettings()
    api_key = _resolve_api_key(resolved_provider)

    if api_key is None:
        return None

    resolved_timeouts = timeouts or TimeoutSettings()
    base_url = _resolve_base_url(resolved_provider)
    adapter: ChatCapability
    if resolved_provider.name is ProviderName.GEMINI:
        adapter = _create_gemini_chat_capability(api_key=api_key, base_url=base_url)
    else:
        client = (
            AsyncOpenAI(api_key=api_key, base_url=base_url)
            if base_url is not None
            else AsyncOpenAI(api_key=api_key)
        )
        adapter = (
            OllamaChatCapability(client)
            if resolved_provider.name is ProviderName.OLLAMA
            else OpenAIChatCapability(client)
        )

    return LoggingProviderChatCapability(
        TimeoutChatCapability(
            adapter,
            provider_request_seconds=resolved_timeouts.provider_request_seconds,
            stream_idle_seconds=resolved_timeouts.stream_idle_seconds,
        ),
        provider=getattr(adapter, "provider_name", str(resolved_provider.name)),
        tracer=tracer,
    )


def create_batch_capability_from_environment(
    *, provider: ProviderSettings | None = None
) -> BatchCapability | None:
    """Create the configured OpenAI batch-inference capability."""
    resolved_provider = provider or ProviderSettings()
    if resolved_provider.name is not ProviderName.OPENAI:
        return None
    api_key = _resolve_api_key(resolved_provider)
    if api_key is None:
        return None
    return OpenAIBatchCapability(AsyncOpenAI(api_key=api_key))


def create_embeddings_capability_from_environment(
    *,
    provider: ProviderSettings | None = None,
) -> EmbeddingsCapability | None:
    """Create the configured OpenAI-compatible embeddings capability."""
    resolved_provider = provider or ProviderSettings()
    if resolved_provider.name is ProviderName.GEMINI:
        return None
    api_key = _resolve_api_key(resolved_provider)
    if api_key is None:
        return None

    base_url = _resolve_base_url(resolved_provider)
    client = (
        AsyncOpenAI(api_key=api_key, base_url=base_url)
        if base_url is not None
        else AsyncOpenAI(api_key=api_key)
    )
    return OpenAIEmbeddingsCapability(client)


def create_image_generation_capability_from_environment(
    *,
    provider: ProviderSettings | None = None,
) -> ImageGenerationCapability | None:
    """Create the configured OpenAI image-generation capability."""
    resolved_provider = provider or ProviderSettings()
    api_key = _resolve_api_key(resolved_provider)
    if api_key is None:
        return None
    base_url = _resolve_base_url(resolved_provider)
    client = (
        AsyncOpenAI(api_key=api_key, base_url=base_url)
        if base_url is not None
        else AsyncOpenAI(api_key=api_key)
    )
    return OpenAIImageGenerationCapability(client)


def create_moderation_capability_from_environment(
    *,
    provider: ProviderSettings | None = None,
) -> ModerationCapability | None:
    """Create the configured OpenAI moderation capability."""
    resolved_provider = provider or ProviderSettings()
    api_key = _resolve_api_key(resolved_provider)
    if api_key is None:
        return None
    base_url = _resolve_base_url(resolved_provider)
    client = (
        AsyncOpenAI(api_key=api_key, base_url=base_url)
        if base_url is not None
        else AsyncOpenAI(api_key=api_key)
    )
    return OpenAIModerationCapability(client)


def create_reranking_capability_from_environment(
    *, reranking: RerankingSettings | None = None
) -> RerankingCapability | None:
    """Create the configured privately hosted TEI reranking capability."""
    resolved = reranking or RerankingSettings()
    if resolved.base_url is None:
        return None
    headers = (
        {"Authorization": f"Bearer {resolved.api_key.get_secret_value()}"}
        if resolved.api_key is not None
        else None
    )
    return TEIRerankingCapability(
        httpx.AsyncClient(base_url=str(resolved.base_url), headers=headers)
    )


def create_transcription_capability_from_environment(
    *,
    provider: ProviderSettings | None = None,
) -> TranscriptionCapability | None:
    """Create the configured OpenAI audio-transcription capability."""
    resolved_provider = provider or ProviderSettings()
    api_key = _resolve_api_key(resolved_provider)
    if api_key is None:
        return None
    base_url = _resolve_base_url(resolved_provider)
    client = (
        AsyncOpenAI(api_key=api_key, base_url=base_url)
        if base_url is not None
        else AsyncOpenAI(api_key=api_key)
    )
    return OpenAITranscriptionCapability(client)


def create_speech_capability_from_environment(
    *,
    provider: ProviderSettings | None = None,
) -> SpeechCapability | None:
    """Create the configured OpenAI text-to-speech capability."""
    resolved_provider = provider or ProviderSettings()
    api_key = _resolve_api_key(resolved_provider)
    if api_key is None:
        return None
    base_url = _resolve_base_url(resolved_provider)
    client = (
        AsyncOpenAI(api_key=api_key, base_url=base_url)
        if base_url is not None
        else AsyncOpenAI(api_key=api_key)
    )
    return OpenAISpeechCapability(client)


def create_video_capability_from_environment(
    *, provider: ProviderSettings | None = None
) -> VideoCapability | None:
    """Create the configured OpenAI video-jobs capability."""
    resolved_provider = provider or ProviderSettings()
    api_key = _resolve_api_key(resolved_provider)
    if api_key is None:
        return None
    base_url = _resolve_base_url(resolved_provider)
    client = (
        AsyncOpenAI(api_key=api_key, base_url=base_url)
        if base_url
        else AsyncOpenAI(api_key=api_key)
    )
    return OpenAIVideoCapability(client)


def create_provider_health_check_from_environment(
    *,
    provider: ProviderSettings | None = None,
    readiness: ReadinessSettings | None = None,
) -> DependencyHealthCheck | None:
    """Create an opt-in provider dependency health check.

    Args:
        provider: Optional provider configuration.
        readiness: Optional dependency readiness configuration.

    Returns:
        A configured bounded provider check, or ``None`` when dependency checks
        are disabled.
    """
    resolved_provider = provider or ProviderSettings()
    resolved_readiness = readiness or ReadinessSettings()

    if not resolved_readiness.dependency_checks_enabled:
        return None

    if resolved_provider.name is ProviderName.GEMINI:
        return None

    api_key = _resolve_api_key(resolved_provider)

    if api_key is None:
        return UnavailableDependencyHealthCheck(
            provider=resolved_provider.name,
            model=resolved_readiness.required_model,
            reason=DependencyFailureReason.PROVIDER_NOT_CONFIGURED,
        )

    base_url = _resolve_base_url(resolved_provider)
    client = (
        AsyncOpenAI(api_key=api_key, base_url=base_url)
        if base_url is not None
        else AsyncOpenAI(api_key=api_key)
    )
    return OpenAICompatibleProviderHealthCheck(
        client,
        provider=resolved_provider.name,
        model=resolved_readiness.required_model,
    )


def _resolve_api_key(provider: ProviderSettings) -> str | None:
    """Resolve an SDK credential while preserving legacy OpenAI settings."""
    if provider.api_key is not None:
        value = provider.api_key.get_secret_value().strip()

        if value:
            return value

    if provider.name is ProviderName.OLLAMA:
        return OLLAMA_DEFAULT_API_KEY

    if provider.name is ProviderName.GEMINI:
        gemini_key = (
            os.getenv("GEMINI_API_KEY", "").strip() or os.getenv("GOOGLE_API_KEY", "").strip()
        )
        return gemini_key or None

    legacy_value = os.getenv("OPENAI_API_KEY", "").strip()
    return legacy_value or None


def _create_gemini_chat_capability(*, api_key: str, base_url: str | None) -> ChatCapability:
    """Instantiate GeminiChatCapability when trussium-provider-gemini is installed."""
    try:
        module = importlib.import_module("trussium_provider_gemini")
    except ImportError as exc:
        raise RuntimeError(
            "Provider 'gemini' requires the trussium-provider-gemini package."
        ) from exc
    cls = module.GeminiChatCapability
    kwargs: dict[str, str] = {"api_key": api_key}
    if base_url is not None:
        kwargs["base_url"] = base_url
    return cast(ChatCapability, cls(**kwargs))


def _resolve_base_url(provider: ProviderSettings) -> str | None:
    """Resolve an OpenAI-compatible API URL for the configured provider."""
    if provider.base_url is not None:
        return str(provider.base_url).rstrip("/")

    if provider.name is ProviderName.OLLAMA:
        return OLLAMA_DEFAULT_BASE_URL

    legacy_value = os.getenv("OPENAI_BASE_URL", "").strip()
    return legacy_value.rstrip("/") or None
