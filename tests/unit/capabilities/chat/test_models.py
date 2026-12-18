"""Tests for normalized chat-completion contracts."""

import pytest
from pydantic import TypeAdapter, ValidationError

from trussium.capabilities.chat import (
    ChatCompletionChoice,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatImageContentPart,
    ChatMessage,
    ChatRole,
    ChatStreamDeltaEvent,
    ChatStreamEvent,
    ChatTextContentPart,
    ChatToolCall,
    ChatToolChoiceFunction,
    ChatToolDefinition,
    FinishReason,
    TokenUsage,
)


def test_chat_completion_request_accepts_valid_input() -> None:
    """A minimal valid chat request should be accepted."""
    request = ChatCompletionRequest(
        model="trussium-default",
        messages=[
            ChatMessage(
                role=ChatRole.USER,
                content="Hello, Trussium.",
            )
        ],
    )

    assert request.model == "trussium-default"
    assert request.messages[0].role is ChatRole.USER
    assert request.stream is False
    assert request.temperature is None
    assert request.max_output_tokens is None


def test_chat_completion_request_requires_messages() -> None:
    """A request without messages should be rejected."""
    with pytest.raises(ValidationError):
        ChatCompletionRequest(
            model="trussium-default",
            messages=[],
        )


def test_chat_request_strips_nonblank_model_and_message_content() -> None:
    """Normalized request strings should reject whitespace-only values and strip padding."""
    request = ChatCompletionRequest(
        model="  trussium-default  ",
        messages=[ChatMessage(role=ChatRole.USER, content="  Hello.  ")],
    )

    assert request.model == "trussium-default"
    assert request.messages[0].content == "Hello."

    with pytest.raises(ValidationError):
        ChatCompletionRequest(model="   ", messages=[ChatMessage(role=ChatRole.USER, content="Hi")])

    with pytest.raises(ValidationError):
        ChatMessage(role=ChatRole.USER, content="   ")


def test_chat_completion_request_rejects_invalid_temperature() -> None:
    """Temperature values outside the supported range should fail."""
    with pytest.raises(ValidationError):
        ChatCompletionRequest(
            model="trussium-default",
            messages=[
                ChatMessage(
                    role=ChatRole.USER,
                    content="Hello.",
                )
            ],
            temperature=2.1,
        )


def test_chat_contracts_reject_unknown_fields() -> None:
    """Unknown fields should not silently enter normalized contracts."""
    with pytest.raises(ValidationError):
        ChatMessage.model_validate(
            {
                "role": "user",
                "content": "Hello.",
                "unexpected": True,
            }
        )


def test_chat_contracts_are_immutable() -> None:
    """Validated contracts should not be mutated during execution."""
    message = ChatMessage(
        role=ChatRole.USER,
        content="Original content.",
    )

    with pytest.raises(ValidationError):
        message.content = "Changed content."


def test_token_usage_accepts_consistent_total() -> None:
    """Token totals should match input and output usage."""
    usage = TokenUsage(
        input_tokens=4,
        output_tokens=6,
        total_tokens=10,
    )

    assert usage.total_tokens == 10


def test_token_usage_rejects_inconsistent_total() -> None:
    """Inconsistent token totals should be rejected."""
    with pytest.raises(
        ValidationError,
        match="total_tokens must equal",
    ):
        TokenUsage(
            input_tokens=4,
            output_tokens=6,
            total_tokens=9,
        )


def test_chat_completion_response_serializes_normalized_data() -> None:
    """A normalized response should serialize predictably."""
    response = ChatCompletionResponse(
        id="chat-123",
        provider="example-provider",
        model="example-model",
        choices=[
            ChatCompletionChoice(
                index=0,
                message=ChatMessage(
                    role=ChatRole.ASSISTANT,
                    content="Hello from Trussium.",
                ),
                finish_reason=FinishReason.STOP,
            )
        ],
        usage=TokenUsage(
            input_tokens=5,
            output_tokens=4,
            total_tokens=9,
        ),
    )

    serialized = response.model_dump(mode="json")

    assert serialized["id"] == "chat-123"
    assert serialized["provider"] == "example-provider"
    assert serialized["choices"][0]["finish_reason"] == "stop"
    assert serialized["usage"]["total_tokens"] == 9


def test_stream_event_uses_type_discriminator() -> None:
    """The stream-event union should resolve the correct event model."""
    adapter: TypeAdapter[ChatStreamEvent] = TypeAdapter(ChatStreamEvent)

    event = adapter.validate_python(
        {
            "type": "delta",
            "id": "chat-123",
            "content": "Hello",
        }
    )

    assert isinstance(event, ChatStreamDeltaEvent)
    assert event.content == "Hello"


def test_stream_event_rejects_unknown_event_type() -> None:
    """Unsupported streaming event types should be rejected."""
    adapter: TypeAdapter[ChatStreamEvent] = TypeAdapter(ChatStreamEvent)

    with pytest.raises(ValidationError):
        adapter.validate_python(
            {
                "type": "unknown",
                "id": "chat-123",
            }
        )


def test_chat_message_accepts_multimodal_content_parts() -> None:
    """ChatMessage should accept normalized text and image content parts."""
    message = ChatMessage.model_validate(
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "What is on this screen?"},
                {
                    "type": "image",
                    "data": "aGVsbG8=",
                    "media_type": "image/png",
                    "detail": "high",
                },
                {
                    "type": "image",
                    "url": "https://example.com/screenshot.png",
                    "detail": "low",
                },
            ],
        }
    )

    assert isinstance(message.content, list)
    assert isinstance(message.content[0], ChatTextContentPart)
    assert isinstance(message.content[1], ChatImageContentPart)
    assert message.content[1].media_type == "image/png"
    assert message.content[1].detail == "high"
    assert isinstance(message.content[2], ChatImageContentPart)
    assert message.content[2].url == "https://example.com/screenshot.png"


@pytest.mark.parametrize(
    "payload",
    [
        {"role": "user", "content": []},
        {"role": "user", "content": [{"type": "image"}]},
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "url": "https://example.com/a.png",
                    "data": "aGVsbG8=",
                    "media_type": "image/png",
                }
            ],
        },
        {"role": "user", "content": [{"type": "image", "url": "file:///etc/passwd"}]},
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "url": "https://example.com/a.png",
                    "media_type": "image/png",
                }
            ],
        },
        {"role": "user", "content": [{"type": "image", "data": "aGVsbG8="}]},
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "data": "not-valid-base64!!!",
                    "media_type": "image/png",
                }
            ],
        },
    ],
)
def test_chat_message_rejects_invalid_multimodal_content(
    payload: dict[str, object],
) -> None:
    """Invalid multimodal content parts should be rejected."""
    with pytest.raises(ValidationError):
        ChatMessage.model_validate(payload)


def test_chat_request_accepts_tool_definitions_and_tool_round_trip() -> None:
    """ChatCompletionRequest and ChatMessage should support tool calls and tool results."""
    request = ChatCompletionRequest(
        model="trussium-default",
        tools=[
            ChatToolDefinition(
                name="read_file",
                description="Read a workspace file.",
                parameters={
                    "type": "object",
                    "properties": {"path": {"type": "string"}},
                    "required": ["path"],
                },
                strict=True,
            )
        ],
        messages=[
            ChatMessage(role=ChatRole.USER, content="Read README.md"),
            ChatMessage(
                role=ChatRole.ASSISTANT,
                tool_calls=[
                    ChatToolCall(
                        id="call_1",
                        name="read_file",
                        arguments={"path": "README.md"},
                    )
                ],
            ),
            ChatMessage(
                role=ChatRole.TOOL,
                tool_call_id="call_1",
                content="# Trussium",
            ),
        ],
    )

    assert request.tools is not None
    assert request.tools[0].name == "read_file"
    assert request.messages[1].tool_calls is not None
    assert request.messages[1].tool_calls[0].id == "call_1"
    assert request.messages[2].tool_call_id == "call_1"


def test_chat_request_accepts_named_required_tool_choice() -> None:
    request = ChatCompletionRequest(
        model="trussium-default",
        tools=[ChatToolDefinition(name="search_files")],
        tool_choice={"type": "function", "name": "search_files"},
        messages=[ChatMessage(role=ChatRole.USER, content="Search for a file.")],
    )

    assert request.tool_choice == ChatToolChoiceFunction(name="search_files")


def test_chat_request_rejects_tool_choice_without_a_matching_tool() -> None:
    with pytest.raises(ValidationError, match="tool_choice"):
        ChatCompletionRequest(
            model="trussium-default",
            tools=[ChatToolDefinition(name="read_file")],
            tool_choice={"type": "function", "name": "search_files"},
            messages=[ChatMessage(role=ChatRole.USER, content="Search for a file.")],
        )

    with pytest.raises(ValidationError, match="requires tools"):
        ChatCompletionRequest(
            model="trussium-default",
            tool_choice="required",
            messages=[ChatMessage(role=ChatRole.USER, content="Search for a file.")],
        )


@pytest.mark.parametrize(
    "payload",
    [
        {"role": "tool", "content": "result"},
        {"role": "tool", "tool_call_id": "call_1"},
        {"role": "user", "content": "hi", "tool_call_id": "call_1"},
        {
            "role": "user",
            "content": "hi",
            "tool_calls": [{"id": "call_1", "name": "f", "arguments": {}}],
        },
        {"role": "assistant"},
    ],
)
def test_chat_message_rejects_invalid_tool_combinations(
    payload: dict[str, object],
) -> None:
    """Invalid combinations of role, content, tool_calls, and tool_call_id should fail."""
    with pytest.raises(ValidationError):
        ChatMessage.model_validate(payload)
