"""Provider-neutral chat-completion contracts."""

import base64
import binascii
from enum import StrEnum
from typing import Annotated, Any, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from trussium.capabilities.validation import NonBlankString

ChatImageDetail = Literal["auto", "low", "high"]
ChatImageMediaType = Literal["image/png", "image/jpeg", "image/webp", "image/gif"]


class _ChatContract(BaseModel):
    """Base configuration shared by chat contracts."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )


class ChatRole(StrEnum):
    """Roles supported by normalized chat messages."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class FinishReason(StrEnum):
    """Normalized reasons for completion termination."""

    STOP = "stop"
    LENGTH = "length"
    TOOL_CALL = "tool_call"
    CONTENT_FILTER = "content_filter"
    ERROR = "error"


class ChatTextContentPart(_ChatContract):
    """A normalized text part in a multimodal chat message."""

    type: Literal["text"] = "text"
    text: NonBlankString


class ChatImageContentPart(_ChatContract):
    """A normalized image part in a multimodal chat message."""

    type: Literal["image"] = "image"
    url: NonBlankString | None = None
    data: NonBlankString | None = None
    media_type: ChatImageMediaType | None = None
    detail: ChatImageDetail = "auto"

    @model_validator(mode="after")
    def validate_image_source(self) -> Self:
        """Ensure exactly one valid image source (HTTP(S) URL or base64 data) is provided."""
        has_url = self.url is not None
        has_data = self.data is not None

        if has_url == has_data:
            raise ValueError("image content part must provide exactly one of url or data")

        if self.url is not None:
            if not (self.url.startswith("https://") or self.url.startswith("http://")):
                raise ValueError("image url must start with http:// or https://")
            if self.media_type is not None:
                raise ValueError("media_type is only supported with base64 data")

        if self.data is not None:
            if self.media_type is None:
                raise ValueError("media_type is required when providing base64 image data")
            try:
                base64.b64decode(self.data, validate=True)
            except (binascii.Error, ValueError) as exc:
                raise ValueError("image data must be valid base64") from exc

        return self


ChatContentPart = Annotated[
    ChatTextContentPart | ChatImageContentPart,
    Field(discriminator="type"),
]


class ChatToolDefinition(_ChatContract):
    """Provider-neutral function tool definition exposed to the model."""

    name: NonBlankString
    description: NonBlankString | None = None
    parameters: dict[str, Any] = Field(default_factory=lambda: {"type": "object", "properties": {}})
    strict: bool | None = None


class ChatToolChoiceFunction(_ChatContract):
    """Require the provider to call one named function from ``tools``."""

    type: Literal["function"] = "function"
    name: NonBlankString


ChatToolChoice = Literal["auto", "none", "required"] | ChatToolChoiceFunction


class ChatToolCall(_ChatContract):
    """A normalized tool invocation emitted by an assistant message."""

    id: NonBlankString
    name: NonBlankString
    arguments: dict[str, Any] = Field(default_factory=dict)


class ChatMessage(_ChatContract):
    """A normalized message in a chat conversation."""

    role: ChatRole
    content: NonBlankString | Annotated[list[ChatContentPart], Field(min_length=1)] | None = None
    tool_calls: Annotated[list[ChatToolCall], Field(min_length=1)] | None = None
    tool_call_id: NonBlankString | None = None

    @model_validator(mode="after")
    def validate_message_shape(self) -> Self:
        """Enforce role-specific content and tool-call invariants."""
        if self.role == ChatRole.TOOL:
            if self.tool_call_id is None:
                raise ValueError("tool_call_id is required for tool messages")
            if self.content is None:
                raise ValueError("content is required for tool messages")
            if self.tool_calls is not None:
                raise ValueError("tool_calls is only allowed on assistant messages")
            return self

        if self.tool_call_id is not None:
            raise ValueError("tool_call_id is only allowed on tool messages")

        if self.role == ChatRole.ASSISTANT:
            if self.content is None and self.tool_calls is None:
                raise ValueError("assistant message requires content or tool_calls")
            return self

        if self.content is None:
            raise ValueError("content is required for system and user messages")
        if self.tool_calls is not None:
            raise ValueError("tool_calls is only allowed on assistant messages")
        return self


class ChatCompletionRequest(_ChatContract):
    """A provider-neutral chat-completion request."""

    model: NonBlankString
    messages: list[ChatMessage] = Field(min_length=1)
    tools: Annotated[list[ChatToolDefinition], Field(min_length=1)] | None = None
    tool_choice: ChatToolChoice | None = None
    temperature: float | None = Field(
        default=None,
        ge=0,
        le=2,
    )
    max_output_tokens: int | None = Field(
        default=None,
        gt=0,
    )
    stream: bool = False

    @model_validator(mode="after")
    def validate_tool_choice(self) -> Self:
        if self.tool_choice is None:
            return self
        if self.tools is None:
            raise ValueError("tool_choice requires tools")
        if (
            isinstance(self.tool_choice, ChatToolChoiceFunction)
            and self.tool_choice.name not in {tool.name for tool in self.tools}
        ):
            raise ValueError("tool_choice function must name a supplied tool")
        return self


class TokenUsage(_ChatContract):
    """Normalized token usage for a completed request."""

    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)
    source: Literal["reported", "estimated", "unknown"] = "reported"

    @model_validator(mode="after")
    def validate_total_tokens(self) -> Self:
        """Ensure the reported total matches input and output usage."""
        expected_total = self.input_tokens + self.output_tokens

        if self.total_tokens != expected_total:
            message = "total_tokens must equal input_tokens plus output_tokens"
            raise ValueError(message)

        return self


class ChatCompletionChoice(_ChatContract):
    """One normalized result from a chat completion."""

    index: int = Field(ge=0)
    message: ChatMessage
    finish_reason: FinishReason


class ChatCompletionResponse(_ChatContract):
    """A provider-neutral chat-completion response."""

    id: str = Field(min_length=1)
    provider: str = Field(min_length=1)
    model: str = Field(min_length=1)
    choices: list[ChatCompletionChoice] = Field(min_length=1)
    usage: TokenUsage


class ChatStreamStartEvent(_ChatContract):
    """Event emitted when a streamed completion starts."""

    type: Literal["start"] = "start"
    id: str = Field(min_length=1)
    provider: str = Field(min_length=1)
    model: str = Field(min_length=1)


class ChatStreamDeltaEvent(_ChatContract):
    """Event containing incremental generated content."""

    type: Literal["delta"] = "delta"
    id: str = Field(min_length=1)
    content: str = Field(min_length=1)


class ChatStreamEndEvent(_ChatContract):
    """Event emitted when a streamed completion finishes."""

    type: Literal["end"] = "end"
    id: str = Field(min_length=1)
    finish_reason: FinishReason
    usage: TokenUsage | None = None


class ChatStreamErrorEvent(_ChatContract):
    """Event emitted when streamed completion processing fails."""

    type: Literal["error"] = "error"
    id: str | None = Field(default=None, min_length=1)
    code: str = Field(min_length=1)
    message: str = Field(min_length=1)


ChatStreamEvent = Annotated[
    ChatStreamStartEvent | ChatStreamDeltaEvent | ChatStreamEndEvent | ChatStreamErrorEvent,
    Field(discriminator="type"),
]
