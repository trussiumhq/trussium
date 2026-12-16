"""Chat-completion API endpoints."""

import logging
from collections.abc import AsyncIterator
from typing import Annotated, cast

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from starlette.responses import Response

from trussium.api.dependencies import get_capability_execution_pipeline
from trussium.api.errors import capability_error_status_code
from trussium.api.sse import (
    ClosableStreamingResponse,
    stream_encoded_chat_events,
)
from trussium.capabilities.chat import (
    CHAT_CAPABILITY_NAME,
    ChatCapability,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatStreamEndEvent,
    ChatStreamErrorEvent,
    ChatStreamEvent,
    ChatStreamStartEvent,
)
from trussium.capabilities.errors import CapabilityExecutionError
from trussium.capabilities.execution import CapabilityExecutionPipeline
from trussium.capabilities.registry import (
    CapabilityContractMismatchError,
    CapabilityNotFoundError,
)
from trussium.config import resolve_model_alias
from trussium.errors import ProviderError
from trussium.providers import Provider, ProviderRouter
from trussium.runtime import UsageMeter, UsageQuotaExceededError
from trussium.runtime.idempotency import IdempotencyConflictError, IdempotencyStore
from trussium.runtime.usage_export import UsageEventOutbox

router = APIRouter(
    prefix="/v1/chat",
    tags=["chat"],
)
logger = logging.getLogger(__name__)


@router.post(
    "/completions",
    response_model=ChatCompletionResponse,
    status_code=status.HTTP_200_OK,
    summary="Create a chat completion",
    responses={
        status.HTTP_200_OK: {
            "description": ("A normalized JSON completion or a server-sent event stream."),
            "content": {
                "application/json": {
                    "schema": {
                        "$ref": ("#/components/schemas/ChatCompletionResponse"),
                    }
                },
                "text/event-stream": {
                    "schema": {
                        "type": "string",
                    }
                },
            },
        },
        status.HTTP_400_BAD_REQUEST: {
            "description": "The provider rejected the request.",
        },
        status.HTTP_429_TOO_MANY_REQUESTS: {
            "description": "The provider rate limit was exceeded.",
        },
        status.HTTP_502_BAD_GATEWAY: {
            "description": ("The configured provider could not serve the request."),
        },
        status.HTTP_503_SERVICE_UNAVAILABLE: {
            "description": ("The configured provider is temporarily unavailable."),
        },
        status.HTTP_504_GATEWAY_TIMEOUT: {
            "description": "The configured provider request timed out.",
        },
    },
)
async def create_chat_completion(
    request: ChatCompletionRequest,
    http_request: Request,
    pipeline: Annotated[
        CapabilityExecutionPipeline,
        Depends(get_capability_execution_pipeline),
    ],
) -> Response:
    """Execute a normalized chat completion.

    Args:
        request: Normalized chat-completion request.
        pipeline: Application-owned provider-neutral execution pipeline.

    Returns:
        A normalized JSON response or an SSE streaming response.

    Raises:
        HTTPException: When non-streaming capability execution fails.
    """
    model = resolve_model_alias(
        request.model,
        getattr(http_request.app.state, "model_aliases", {}),
    )
    effective_request = request.model_copy(update={"model": model})
    model_candidates = getattr(http_request.app.state, "model_fallbacks", {}).get(model, (model,))

    if request.stream:
        try:
            events = pipeline.stream(
                CHAT_CAPABILITY_NAME,
                lambda capability: _require_chat_capability(capability).stream(effective_request),
                model=model,
            )
        except CapabilityNotFoundError as error:
            raise _chat_capability_unavailable() from error

        usage_meter = getattr(http_request.app.state, "usage_meter", None)
        usage_outbox = getattr(http_request.app.state, "usage_outbox", None)
        if isinstance(usage_meter, UsageMeter) or isinstance(usage_outbox, UsageEventOutbox):
            events = _record_stream_usage(
                events,
                usage_meter if isinstance(usage_meter, UsageMeter) else None,
                usage_outbox if isinstance(usage_outbox, UsageEventOutbox) else None,
            )

        return ClosableStreamingResponse(
            content=stream_encoded_chat_events(events),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
            },
        )

    try:
        router = cast(
            ProviderRouter | None,
            getattr(http_request.app.state, "provider_router", None),
        )
        candidates = router.candidates(CHAT_CAPABILITY_NAME) if router is not None else ()

        async def execute() -> ChatCompletionResponse:
            if router is not None and candidates:
                return cast(
                    ChatCompletionResponse,
                    await router.execute_with_fallback(
                        CHAT_CAPABILITY_NAME,
                        lambda provider: _complete_provider_with_models(
                            provider, effective_request, model_candidates
                        ),
                    ),
                )
            return await pipeline.execute(
                CHAT_CAPABILITY_NAME,
                lambda capability: _require_chat_capability(capability).complete(effective_request),
                model=model,
            )

        key = http_request.headers.get("idempotency-key")
        store = cast(
            IdempotencyStore | None,
            getattr(http_request.app.state, "idempotency_store", None),
        )
        completion = (
            await store.execute(key, effective_request.model_dump(mode="json"), execute)
            if key and store is not None
            else await execute()
        )
    except CapabilityNotFoundError as error:
        raise _chat_capability_unavailable() from error
    except CapabilityExecutionError as error:
        raise HTTPException(
            status_code=capability_error_status_code(error.category),
            detail={
                "code": error.code,
                "message": error.message,
            },
        ) from error
    except ProviderError as error:
        # Translate adapter-owned response failures at the HTTP boundary so
        # they do not become generic 500s or change provider retry behavior.
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={
                "code": "chat_provider_response_invalid",
                "message": "The configured chat provider could not return a usable response.",
            },
        ) from error
    except IdempotencyConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    usage_outbox = getattr(http_request.app.state, "usage_outbox", None)
    if isinstance(usage_outbox, UsageEventOutbox):
        try:
            usage_outbox.enqueue(
                provider=completion.provider,
                model=completion.model,
                outcome="success",
                token_provenance=completion.usage.source,
                input_tokens=completion.usage.input_tokens,
                output_tokens=completion.usage.output_tokens,
                total_tokens=completion.usage.total_tokens,
            )
        except Exception as error:
            logger.warning(
                "Usage export event could not be queued",
                extra={"error_type": type(error).__name__},
            )

    usage_meter = getattr(http_request.app.state, "usage_meter", None)
    if isinstance(usage_meter, UsageMeter):
        try:
            usage_meter.record(
                input_tokens=completion.usage.input_tokens,
                output_tokens=completion.usage.output_tokens,
                total_tokens=completion.usage.total_tokens,
                usage_source=completion.usage.source,
            )
        except UsageQuotaExceededError as error:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail={"code": "usage_quota_exceeded", "message": "Usage quota exceeded."},
            ) from error

    runtime_metrics = getattr(http_request.app.state, "runtime_metrics", None)
    if (
        not (router is not None and candidates)
        and runtime_metrics is not None
        and hasattr(runtime_metrics, "record_provider_call")
    ):
        runtime_metrics.record_provider_call(
            provider=getattr(completion, "provider", None) or "auto",
            model=getattr(completion, "model", None) or effective_request.model,
            outcome="success",
            latency_ms=0.0,
            input_tokens=completion.usage.input_tokens,
            output_tokens=completion.usage.output_tokens,
            total_tokens=completion.usage.total_tokens,
        )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=completion.model_dump(mode="json", exclude_none=True),
    )


async def _record_stream_usage(
    events: AsyncIterator[ChatStreamEvent],
    usage_meter: UsageMeter | None,
    usage_outbox: UsageEventOutbox | None = None,
) -> AsyncIterator[ChatStreamEvent]:
    """Meter one streaming request at its terminal event without false zeroes."""
    recorded = False
    provider = "unknown"
    model = "unknown"
    try:
        async for event in events:
            if isinstance(event, ChatStreamStartEvent):
                provider = event.provider
                model = event.model
            if isinstance(event, ChatStreamEndEvent):
                usage = event.usage
                if usage_outbox is not None:
                    try:
                        usage_outbox.enqueue(
                            provider=provider,
                            model=model,
                            outcome="success",
                            token_provenance=usage.source if usage is not None else "unknown",
                            input_tokens=usage.input_tokens if usage is not None else None,
                            output_tokens=usage.output_tokens if usage is not None else None,
                            total_tokens=usage.total_tokens if usage is not None else None,
                        )
                    except Exception as error:
                        logger.warning(
                            "Usage export event could not be queued",
                            extra={"error_type": type(error).__name__},
                        )
                if usage_meter is not None:
                    try:
                        usage_meter.record(
                            input_tokens=usage.input_tokens if usage is not None else None,
                            output_tokens=usage.output_tokens if usage is not None else None,
                            total_tokens=usage.total_tokens if usage is not None else None,
                            usage_source=usage.source if usage is not None else "unknown",
                        )
                    except UsageQuotaExceededError:
                        yield ChatStreamErrorEvent(
                            id=event.id,
                            code="usage_quota_exceeded",
                            message="Usage quota exceeded.",
                        )
                        recorded = True
                        return
                recorded = True
            elif isinstance(event, ChatStreamErrorEvent):
                if usage_meter is not None:
                    usage_meter.record()
                recorded = True
            yield event
    finally:
        if not recorded and usage_meter is not None:
            usage_meter.record()


def _require_chat_capability(capability: object) -> ChatCapability:
    """Return a validated chat contract from the generic execution boundary."""
    if not isinstance(capability, ChatCapability):
        raise CapabilityContractMismatchError(CHAT_CAPABILITY_NAME)

    return capability


async def _complete_provider(
    provider: Provider, request: ChatCompletionRequest
) -> ChatCompletionResponse:
    """Complete a request using the provider's registered chat capability."""
    for capability in provider.capabilities:
        if isinstance(capability, ChatCapability):
            return await capability.complete(request)
    raise CapabilityContractMismatchError(CHAT_CAPABILITY_NAME)


async def _complete_provider_with_models(
    provider: Provider,
    request: ChatCompletionRequest,
    models: tuple[str, ...],
) -> ChatCompletionResponse:
    """Try ordered model IDs for one provider on transient failures."""
    capability = next(
        (item for item in provider.capabilities if isinstance(item, ChatCapability)),
        None,
    )
    if capability is None:
        raise CapabilityContractMismatchError(CHAT_CAPABILITY_NAME)
    from trussium.providers.retry import ProviderFailureClass, classify_failure

    for index, candidate in enumerate(models):
        try:
            return await capability.complete(request.model_copy(update={"model": candidate}))
        except BaseException as error:
            if (
                classify_failure(error)
                not in {
                    ProviderFailureClass.RATE_LIMITED,
                    ProviderFailureClass.TIMEOUT,
                    ProviderFailureClass.CONNECTION,
                    ProviderFailureClass.UPSTREAM,
                }
                or index == len(models) - 1
            ):
                raise
    raise AssertionError("Model fallback exhausted without a result")


def _chat_capability_unavailable() -> HTTPException:
    """Create the stable missing-chat HTTP failure."""
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail={
            "code": "chat_capability_unavailable",
            "message": "No chat provider is configured.",
        },
    )
