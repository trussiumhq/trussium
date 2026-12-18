"""Tests for the OpenAI chat capability adapter."""

import asyncio
from collections.abc import AsyncGenerator, AsyncIterator
from dataclasses import dataclass
from typing import Any, cast

import httpx
import pytest
from opentelemetry import trace
from opentelemetry.trace import NonRecordingSpan, SpanContext, TraceFlags

from openai import (
    AsyncOpenAI,
    AuthenticationError,
    RateLimitError,
)
from trussium.capabilities.chat import (
    ChatCapability,
    ChatCompletionRequest,
    ChatImageContentPart,
    ChatMessage,
    ChatRole,
    ChatStreamDeltaEvent,
    ChatStreamEndEvent,
    ChatStreamErrorEvent,
    ChatStreamEvent,
    ChatStreamStartEvent,
    ChatTextContentPart,
    ChatToolCall,
    ChatToolChoiceFunction,
    ChatToolDefinition,
    FinishReason,
)
from trussium.capabilities.errors import (
    CapabilityErrorCategory,
    CapabilityExecutionError,
)
from trussium.providers.openai import OpenAIChatCapability


@dataclass(frozen=True)
class FakeUsage:
    """Fake OpenAI token usage."""

    input_tokens: int
    output_tokens: int
    total_tokens: int


@dataclass(frozen=True)
class FakeIncompleteDetails:
    """Fake incomplete-response details."""

    reason: str


@dataclass(frozen=True)
class FakeResponseError:
    """Fake OpenAI response error."""

    code: str | None
    message: str


@dataclass(frozen=True)
class FakeResponse:
    """Minimal response used by adapter tests."""

    id: str
    model: str
    output_text: str
    usage: FakeUsage | None
    status: str | None = "completed"
    incomplete_details: FakeIncompleteDetails | None = None
    error: FakeResponseError | None = None


@dataclass(frozen=True)
class FakeStreamEvent:
    """Minimal streaming event used by adapter tests."""

    type: str
    response: FakeResponse | None = None
    delta: str | None = None


class FakeAsyncStream:
    """Asynchronous iterator of fake OpenAI events."""

    def __init__(self, events: list[FakeStreamEvent]) -> None:
        """Initialize the stream with fake events."""
        self._events = events
        self.closed = False

    def __aiter__(self) -> AsyncIterator[FakeStreamEvent]:
        """Return the asynchronous event iterator."""
        return self._iterate()

    async def _iterate(self) -> AsyncIterator[FakeStreamEvent]:
        """Yield configured fake stream events."""
        for event in self._events:
            yield event

    async def close(self) -> None:
        """Record release of the fake upstream connection."""
        self.closed = True


class FakeResponsesResource:
    """Fake implementation of the OpenAI responses resource."""

    def __init__(
        self,
        *,
        response: FakeResponse | None = None,
        events: list[FakeStreamEvent] | None = None,
        error: Exception | None = None,
    ) -> None:
        """Initialize the fake responses resource."""
        self.response = response
        self.events = events or []
        self.error = error
        self.last_request: dict[str, object] | None = None
        self.last_stream: FakeAsyncStream | None = None

    async def create(self, **kwargs: object) -> object:
        """Return a configured response, stream, or exception."""
        self.last_request = kwargs

        if self.error is not None:
            raise self.error

        if kwargs.get("stream") is True:
            self.last_stream = FakeAsyncStream(self.events)
            return self.last_stream

        if self.response is None:
            raise AssertionError("A fake response was not configured")

        return self.response


@dataclass
class FakeOpenAIClient:
    """Fake object matching the client surface used by the adapter."""

    responses: FakeResponsesResource


def create_request(
    *,
    stream: bool = False,
    role: ChatRole = ChatRole.USER,
) -> ChatCompletionRequest:
    """Create a normalized request for adapter tests."""
    return ChatCompletionRequest(
        model="test-model",
        messages=[
            ChatMessage(
                role=role,
                content="Hello.",
            )
        ],
        temperature=0.4,
        max_output_tokens=100,
        stream=stream,
    )


def create_adapter(
    resource: FakeResponsesResource,
) -> OpenAIChatCapability:
    """Create an adapter using an injected fake client."""
    fake_client = FakeOpenAIClient(responses=resource)
    client = cast(AsyncOpenAI, fake_client)

    return OpenAIChatCapability(client)


async def collect_stream(
    capability: ChatCapability,
    request: ChatCompletionRequest,
) -> list[ChatStreamEvent]:
    """Collect normalized streaming events."""
    return [event async for event in capability.stream(request)]


def create_http_response(
    *,
    status_code: int,
) -> httpx.Response:
    """Create an HTTP response for OpenAI exception tests."""
    request = httpx.Request(
        method="POST",
        url="https://api.openai.com/v1/responses",
    )

    return httpx.Response(
        status_code=status_code,
        request=request,
    )


def create_sdk_http_response(*, status_code: int) -> Any:
    """Bridge legacy HTTPX fixtures to both supported SDK transport types."""
    return cast(Any, create_http_response(status_code=status_code))


def active_test_span() -> NonRecordingSpan:
    """Create a stable active span for provider propagation assertions."""
    return NonRecordingSpan(
        SpanContext(
            trace_id=int("0af7651916cd43dd8448eb211c80319c", 16),
            span_id=int("b7ad6b7169203331", 16),
            is_remote=False,
            trace_flags=TraceFlags(TraceFlags.SAMPLED),
        )
    )


def test_adapter_satisfies_chat_capability_protocol() -> None:
    """The OpenAI adapter should satisfy the structural protocol."""
    resource = FakeResponsesResource(
        response=FakeResponse(
            id="resp-1",
            model="test-model",
            output_text="Hello from OpenAI.",
            usage=FakeUsage(
                input_tokens=2,
                output_tokens=4,
                total_tokens=6,
            ),
        )
    )
    adapter = create_adapter(resource)

    assert isinstance(adapter, ChatCapability)


def test_complete_normalizes_openai_response() -> None:
    """A successful OpenAI response should become normalized."""
    resource = FakeResponsesResource(
        response=FakeResponse(
            id="resp-1",
            model="served-model",
            output_text="Hello from OpenAI.",
            usage=FakeUsage(
                input_tokens=3,
                output_tokens=4,
                total_tokens=7,
            ),
        )
    )
    adapter = create_adapter(resource)

    response = asyncio.run(
        adapter.complete(
            create_request(),
        )
    )

    assert response.id == "resp-1"
    assert response.provider == "openai"
    assert response.model == "served-model"
    assert response.choices[0].message.role is ChatRole.ASSISTANT
    assert response.choices[0].message.content == "Hello from OpenAI."
    assert response.choices[0].finish_reason is FinishReason.STOP
    assert response.usage.input_tokens == 3
    assert response.usage.output_tokens == 4
    assert response.usage.total_tokens == 7


def test_complete_translates_request_fields() -> None:
    """Normalized request fields should be passed to OpenAI."""
    resource = FakeResponsesResource(
        response=FakeResponse(
            id="resp-1",
            model="test-model",
            output_text="Hello.",
            usage=FakeUsage(
                input_tokens=1,
                output_tokens=1,
                total_tokens=2,
            ),
        )
    )
    adapter = create_adapter(resource)

    asyncio.run(
        adapter.complete(
            create_request(),
        )
    )

    assert resource.last_request is not None
    assert resource.last_request["model"] == "test-model"
    assert resource.last_request["temperature"] == 0.4
    assert resource.last_request["max_output_tokens"] == 100
    assert resource.last_request["store"] is False
    assert resource.last_request["stream"] is False
    assert resource.last_request["input"] == [
        {
            "role": "user",
            "content": "Hello.",
        }
    ]
    assert resource.last_request["extra_headers"] is None


def test_complete_injects_active_trace_context_per_request() -> None:
    """JSON provider requests should carry the current provider span."""
    resource = FakeResponsesResource(
        response=FakeResponse(
            id="resp-1",
            model="test-model",
            output_text="Hello.",
            usage=FakeUsage(
                input_tokens=1,
                output_tokens=1,
                total_tokens=2,
            ),
        )
    )
    adapter = create_adapter(resource)

    with trace.use_span(active_test_span(), end_on_exit=False):
        asyncio.run(adapter.complete(create_request()))

    assert resource.last_request is not None
    assert resource.last_request["extra_headers"] == {
        "traceparent": "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"
    }


def test_complete_normalizes_length_finish_reason() -> None:
    """Maximum output termination should become length."""
    resource = FakeResponsesResource(
        response=FakeResponse(
            id="resp-1",
            model="test-model",
            output_text="Partial response",
            usage=FakeUsage(
                input_tokens=2,
                output_tokens=10,
                total_tokens=12,
            ),
            status="incomplete",
            incomplete_details=FakeIncompleteDetails(reason="max_output_tokens"),
        )
    )
    adapter = create_adapter(resource)

    response = asyncio.run(
        adapter.complete(
            create_request(),
        )
    )

    assert response.choices[0].finish_reason is FinishReason.LENGTH


@dataclass(frozen=True)
class FakeFunctionCallOutputItem:
    """Fake OpenAI Responses API function_call output item."""

    call_id: str
    name: str
    arguments: str
    type: str = "function_call"


def test_tool_call_and_tool_result_round_trip() -> None:
    """OpenAIChatCapability should map tool definitions, tool calls, and tool results."""
    tool_response = FakeResponse(
        id="resp-tool-1",
        model="test-model",
        output_text="",
        usage=FakeUsage(input_tokens=12, output_tokens=8, total_tokens=20),
    )
    object.__setattr__(
        tool_response,
        "output",
        [
            FakeFunctionCallOutputItem(
                call_id="call_abc",
                name="screenshot",
                arguments='{"full_page": true}',
            )
        ],
    )
    resource = FakeResponsesResource(response=tool_response)
    adapter = create_adapter(resource)

    first_request = ChatCompletionRequest(
        model="test-model",
        tools=[
            ChatToolDefinition(
                name="screenshot",
                description="Capture the current browser viewport.",
                parameters={
                    "type": "object",
                    "properties": {"full_page": {"type": "boolean"}},
                },
            )
        ],
        messages=[ChatMessage(role=ChatRole.USER, content="Take a screenshot.")],
    )
    first_result = asyncio.run(adapter.complete(first_request))

    assert first_result.choices[0].finish_reason is FinishReason.TOOL_CALL
    assert first_result.choices[0].message.tool_calls == [
        ChatToolCall(id="call_abc", name="screenshot", arguments={"full_page": True})
    ]
    assert resource.last_request is not None
    assert resource.last_request["tools"] == [
        {
            "type": "function",
            "name": "screenshot",
            "parameters": {
                "type": "object",
                "properties": {"full_page": {"type": "boolean"}},
            },
            "strict": False,
            "description": "Capture the current browser viewport.",
        }
    ]

    follow_up_items = OpenAIChatCapability._build_input(
        [
            ChatMessage(role=ChatRole.USER, content="Take a screenshot."),
            first_result.choices[0].message,
            ChatMessage(
                role=ChatRole.TOOL,
                tool_call_id="call_abc",
                content=[
                    ChatTextContentPart(text="Captured viewport."),
                    ChatImageContentPart(data="aGVsbG8=", media_type="image/png"),
                ],
            ),
        ]
    )

    assert follow_up_items == [
        {"role": "user", "content": "Take a screenshot."},
        {
            "type": "function_call",
            "call_id": "call_abc",
            "name": "screenshot",
            "arguments": '{"full_page": true}',
        },
        {
            "type": "function_call_output",
            "call_id": "call_abc",
            "output": [
                {"type": "input_text", "text": "Captured viewport."},
                {
                    "type": "input_image",
                    "image_url": "data:image/png;base64,aGVsbG8=",
                    "detail": "auto",
                },
            ],
        },
    ]


def test_named_tool_choice_is_forwarded_to_provider() -> None:
    response = FakeResponse(
        id="resp-forced-tool",
        model="test-model",
        output_text="Tool selected.",
        usage=FakeUsage(input_tokens=1, output_tokens=1, total_tokens=2),
    )
    resource = FakeResponsesResource(response=response)
    adapter = create_adapter(resource)
    request = ChatCompletionRequest(
        model="test-model",
        tools=[ChatToolDefinition(name="search_files")],
        tool_choice=ChatToolChoiceFunction(name="search_files"),
        messages=[ChatMessage(role=ChatRole.USER, content="Search the workspace.")],
    )

    asyncio.run(adapter.complete(request))

    assert resource.last_request is not None
    assert resource.last_request["tool_choice"] == {
        "type": "function",
        "name": "search_files",
    }


def test_stream_injects_active_trace_context_per_request() -> None:
    """Streaming provider requests should carry the current provider span."""
    response = FakeResponse(
        id="resp-stream-1",
        model="test-model",
        output_text="Hello.",
        usage=FakeUsage(
            input_tokens=1,
            output_tokens=1,
            total_tokens=2,
        ),
    )
    resource = FakeResponsesResource(
        events=[
            FakeStreamEvent(type="response.created", response=response),
            FakeStreamEvent(type="response.completed", response=response),
        ]
    )
    adapter = create_adapter(resource)

    with trace.use_span(active_test_span(), end_on_exit=False):
        asyncio.run(collect_stream(adapter, create_request(stream=True)))

    assert resource.last_request is not None
    assert resource.last_request["extra_headers"] == {
        "traceparent": "00-0af7651916cd43dd8448eb211c80319c-b7ad6b7169203331-01"
    }


def test_stream_normalizes_openai_events() -> None:
    """OpenAI streaming events should become normalized events."""
    response = FakeResponse(
        id="resp-stream-1",
        model="served-model",
        output_text="Hello.",
        usage=FakeUsage(
            input_tokens=2,
            output_tokens=2,
            total_tokens=4,
        ),
    )
    resource = FakeResponsesResource(
        events=[
            FakeStreamEvent(
                type="response.created",
                response=response,
            ),
            FakeStreamEvent(
                type="response.output_text.delta",
                delta="Hel",
            ),
            FakeStreamEvent(
                type="response.output_text.delta",
                delta="lo.",
            ),
            FakeStreamEvent(
                type="response.completed",
                response=response,
            ),
        ]
    )
    adapter = create_adapter(resource)

    events = asyncio.run(
        collect_stream(
            adapter,
            create_request(stream=True),
        )
    )

    assert len(events) == 4

    assert isinstance(events[0], ChatStreamStartEvent)
    assert events[0].id == "resp-stream-1"
    assert events[0].provider == "openai"
    assert events[0].model == "served-model"

    assert isinstance(events[1], ChatStreamDeltaEvent)
    assert events[1].content == "Hel"

    assert isinstance(events[2], ChatStreamDeltaEvent)
    assert events[2].content == "lo."

    assert isinstance(events[3], ChatStreamEndEvent)
    assert events[3].finish_reason is FinishReason.STOP
    assert events[3].usage is not None
    assert events[3].usage.total_tokens == 4


def test_stream_close_releases_openai_stream() -> None:
    """Closing normalized iteration should release the upstream connection."""
    response = FakeResponse(
        id="resp-cancelled-stream-1",
        model="served-model",
        output_text="Hello.",
        usage=FakeUsage(
            input_tokens=2,
            output_tokens=2,
            total_tokens=4,
        ),
    )
    resource = FakeResponsesResource(
        events=[
            FakeStreamEvent(
                type="response.created",
                response=response,
            ),
            FakeStreamEvent(
                type="response.output_text.delta",
                delta="Hello.",
            ),
        ]
    )
    adapter = create_adapter(resource)

    async def read_one_and_close() -> ChatStreamEvent:
        events = cast(
            AsyncGenerator[ChatStreamEvent, None],
            adapter.stream(create_request(stream=True)),
        )
        event = await anext(events)
        await events.aclose()
        return event

    event = asyncio.run(read_one_and_close())

    assert isinstance(event, ChatStreamStartEvent)
    assert resource.last_stream is not None
    assert resource.last_stream.closed is True


def test_stream_normalizes_incomplete_response() -> None:
    """Incomplete provider responses should finish cleanly."""
    response = FakeResponse(
        id="resp-incomplete-1",
        model="served-model",
        output_text="Partial output",
        usage=FakeUsage(
            input_tokens=3,
            output_tokens=10,
            total_tokens=13,
        ),
        status="incomplete",
        incomplete_details=FakeIncompleteDetails(reason="max_output_tokens"),
    )
    resource = FakeResponsesResource(
        events=[
            FakeStreamEvent(
                type="response.created",
                response=response,
            ),
            FakeStreamEvent(
                type="response.output_text.delta",
                delta="Partial output",
            ),
            FakeStreamEvent(
                type="response.incomplete",
                response=response,
            ),
        ]
    )
    adapter = create_adapter(resource)

    events = asyncio.run(
        collect_stream(
            adapter,
            create_request(stream=True),
        )
    )

    assert len(events) == 3
    assert isinstance(events[0], ChatStreamStartEvent)
    assert isinstance(events[1], ChatStreamDeltaEvent)
    assert isinstance(events[2], ChatStreamEndEvent)
    assert events[2].finish_reason is FinishReason.LENGTH
    assert events[2].usage is not None
    assert events[2].usage.total_tokens == 13


def test_stream_normalizes_failed_response() -> None:
    """Failed provider events should produce normalized errors."""
    response = FakeResponse(
        id="resp-failed-1",
        model="test-model",
        output_text="",
        usage=None,
        status="failed",
        error=FakeResponseError(
            code="server_error",
            message="The provider failed.",
        ),
    )
    resource = FakeResponsesResource(
        events=[
            FakeStreamEvent(
                type="response.created",
                response=response,
            ),
            FakeStreamEvent(
                type="response.failed",
                response=response,
            ),
        ]
    )
    adapter = create_adapter(resource)

    events = asyncio.run(
        collect_stream(
            adapter,
            create_request(stream=True),
        )
    )

    assert len(events) == 2
    assert isinstance(events[1], ChatStreamErrorEvent)
    assert events[1].id == "resp-failed-1"
    assert events[1].code == "server_error"
    assert events[1].message == "The provider failed."


def test_stream_normalizes_quota_exception() -> None:
    """Streaming quota errors should become normalized events."""
    error = RateLimitError(
        "You exceeded your current quota. Check your billing details.",
        response=create_sdk_http_response(status_code=429),
        body={
            "code": "insufficient_quota",
        },
    )
    resource = FakeResponsesResource(error=error)
    adapter = create_adapter(resource)

    events = asyncio.run(
        collect_stream(
            adapter,
            create_request(stream=True),
        )
    )

    assert len(events) == 1
    assert isinstance(events[0], ChatStreamErrorEvent)
    assert events[0].id is None
    assert events[0].code == "openai_quota_exceeded"
    assert events[0].message == (
        "The configured OpenAI project has no available API quota. "
        "Check its billing, credits, and usage limits."
    )


def test_complete_normalizes_quota_exception() -> None:
    """Non-streaming quota errors should become capability errors."""
    error = RateLimitError(
        "You exceeded your current quota. Check your billing details.",
        response=create_sdk_http_response(status_code=429),
        body={
            "code": "insufficient_quota",
        },
    )
    resource = FakeResponsesResource(error=error)
    adapter = create_adapter(resource)

    with pytest.raises(CapabilityExecutionError) as captured:
        asyncio.run(
            adapter.complete(
                create_request(),
            )
        )

    assert captured.value.code == "openai_quota_exceeded"
    assert captured.value.category is CapabilityErrorCategory.QUOTA_EXCEEDED
    assert captured.value.message == (
        "The configured OpenAI project has no available API quota. "
        "Check its billing, credits, and usage limits."
    )


def test_complete_normalizes_temporary_rate_limit() -> None:
    """Temporary provider throttling should remain distinct from quota."""
    error = RateLimitError(
        "Rate limit reached for requests.",
        response=create_sdk_http_response(status_code=429),
        body={
            "code": "rate_limit_exceeded",
        },
    )
    resource = FakeResponsesResource(error=error)
    adapter = create_adapter(resource)

    with pytest.raises(CapabilityExecutionError) as captured:
        asyncio.run(
            adapter.complete(
                create_request(),
            )
        )

    assert captured.value.code == "openai_rate_limit_exceeded"
    assert captured.value.category is CapabilityErrorCategory.RATE_LIMITED
    assert captured.value.message == (
        "OpenAI temporarily rejected the request because a rate limit was exceeded."
    )


def test_complete_normalizes_authentication_exception() -> None:
    """Provider authentication failures should become capability errors."""
    error = AuthenticationError(
        "Incorrect API key provided.",
        response=create_sdk_http_response(status_code=401),
        body={
            "code": "invalid_api_key",
        },
    )
    resource = FakeResponsesResource(error=error)
    adapter = create_adapter(resource)

    with pytest.raises(CapabilityExecutionError) as captured:
        asyncio.run(
            adapter.complete(
                create_request(),
            )
        )

    assert captured.value.code == "openai_authentication_failed"
    assert captured.value.category is CapabilityErrorCategory.UPSTREAM_AUTHENTICATION
    assert captured.value.message == ("OpenAI authentication failed. Check the configured API key.")


def test_quota_error_code_is_normalized() -> None:
    """Quota failures should use a specific normalized error code."""
    error = RateLimitError(
        "You exceeded your current quota. Check your billing details.",
        response=create_sdk_http_response(status_code=429),
        body={
            "code": "insufficient_quota",
        },
    )

    assert OpenAIChatCapability._api_error_code(error) == "openai_quota_exceeded"
    assert OpenAIChatCapability._api_error_message(error) == (
        "The configured OpenAI project has no available API quota. "
        "Check its billing, credits, and usage limits."
    )
    assert OpenAIChatCapability._api_error_category(error) is CapabilityErrorCategory.QUOTA_EXCEEDED


def test_rate_limit_error_code_is_normalized() -> None:
    """Temporary throttling should remain distinct from quota."""
    error = RateLimitError(
        "Rate limit reached for requests.",
        response=create_sdk_http_response(status_code=429),
        body={
            "code": "rate_limit_exceeded",
        },
    )

    assert OpenAIChatCapability._api_error_code(error) == "openai_rate_limit_exceeded"
    assert OpenAIChatCapability._api_error_message(error) == (
        "OpenAI temporarily rejected the request because a rate limit was exceeded."
    )
    assert OpenAIChatCapability._api_error_category(error) is CapabilityErrorCategory.RATE_LIMITED


def test_authentication_error_code_is_normalized() -> None:
    """Authentication failures should have a stable error code."""
    error = AuthenticationError(
        "Incorrect API key provided.",
        response=create_sdk_http_response(status_code=401),
        body={
            "code": "invalid_api_key",
        },
    )

    assert OpenAIChatCapability._api_error_code(error) == "openai_authentication_failed"
    assert OpenAIChatCapability._api_error_message(error) == (
        "OpenAI authentication failed. Check the configured API key."
    )
    assert (
        OpenAIChatCapability._api_error_category(error)
        is CapabilityErrorCategory.UPSTREAM_AUTHENTICATION
    )


def test_build_input_translates_multimodal_content_parts() -> None:
    """Multimodal text and image parts should map to OpenAI Responses input items."""
    messages = [
        ChatMessage(
            role=ChatRole.USER,
            content=[
                ChatTextContentPart(text="Describe this screenshot."),
                ChatImageContentPart(
                    data="aGVsbG8=",
                    media_type="image/png",
                    detail="high",
                ),
                ChatImageContentPart(
                    url="https://example.com/screen.png",
                    detail="low",
                ),
            ],
        )
    ]

    items = OpenAIChatCapability._build_input(messages)

    assert items == [
        {
            "role": "user",
            "content": [
                {"type": "input_text", "text": "Describe this screenshot."},
                {
                    "type": "input_image",
                    "image_url": "data:image/png;base64,aGVsbG8=",
                    "detail": "high",
                },
                {
                    "type": "input_image",
                    "image_url": "https://example.com/screen.png",
                    "detail": "low",
                },
            ],
        }
    ]
