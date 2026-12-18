"""OpenAI chat capability adapter."""

import json
from collections.abc import AsyncIterator, Mapping
from typing import Any, Literal

from openai import (
    APIConnectionError,
    APIError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
    BadRequestError,
    PermissionDeniedError,
    RateLimitError,
)
from openai.types.responses import (
    EasyInputMessageParam,
    FunctionToolParam,
    Response,
    ResponseFunctionToolCallParam,
    ResponseInputContentParam,
    ResponseInputImageParam,
    ResponseInputParam,
    ResponseInputTextParam,
)
from openai.types.responses.response_input_param import FunctionCallOutput

from trussium.capabilities.chat import (
    ChatCompletionChoice,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatContentPart,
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
    TokenUsage,
)
from trussium.capabilities.errors import (
    CapabilityErrorCategory,
    CapabilityExecutionError,
)
from trussium.errors import ProviderError
from trussium.observability.propagation import outbound_trace_context_headers
from trussium.runtime.streaming import close_async_resource

OpenAIMessageRole = Literal["system", "user", "assistant"]


class OpenAIProviderError(ProviderError):
    """Raised when an OpenAI response cannot be normalized safely."""


class OpenAIChatCapability:
    """OpenAI implementation of the normalized chat capability."""

    provider_name = "openai"
    provider_display_name = "OpenAI"

    def __init__(self, client: AsyncOpenAI) -> None:
        """Initialize the adapter with an asynchronous OpenAI client.

        Args:
            client: Configured asynchronous OpenAI client.
        """
        self._client = client

    async def complete(
        self,
        request: ChatCompletionRequest,
    ) -> ChatCompletionResponse:
        """Execute and normalize a non-streaming OpenAI response.

        Args:
            request: Normalized chat-completion request.

        Returns:
            Normalized chat-completion response.

        Raises:
            CapabilityExecutionError: When the OpenAI API request fails.
            OpenAIProviderError: When the response cannot be normalized.
        """
        try:
            create_kwargs: dict[str, Any] = {
                "model": request.model,
                "input": self._build_input(request.messages),
                "max_output_tokens": request.max_output_tokens,
                "temperature": request.temperature,
                "store": False,
                "stream": False,
                "extra_headers": outbound_trace_context_headers(),
            }
            if request.tools is not None:
                create_kwargs["tools"] = self._build_tools(request.tools)
            if request.tool_choice is not None:
                create_kwargs["tool_choice"] = self._build_tool_choice(request.tool_choice)

            response = await self._client.responses.create(**create_kwargs)
        except APIError as error:
            raise self._normalize_api_error(error) from error

        return self._normalize_response(response)

    async def stream(
        self,
        request: ChatCompletionRequest,
    ) -> AsyncIterator[ChatStreamEvent]:
        """Execute and normalize a streaming OpenAI response."""
        response_id: str | None = None

        try:
            stream_kwargs: dict[str, Any] = {
                "model": request.model,
                "input": self._build_input(request.messages),
                "max_output_tokens": request.max_output_tokens,
                "temperature": request.temperature,
                "store": False,
                "stream": True,
                "extra_headers": outbound_trace_context_headers(),
            }
            if request.tools is not None:
                stream_kwargs["tools"] = self._build_tools(request.tools)
            if request.tool_choice is not None:
                stream_kwargs["tool_choice"] = self._build_tool_choice(request.tool_choice)

            stream = await self._client.responses.create(**stream_kwargs)

            try:
                async for event in stream:
                    if event.type == "response.created":
                        response = event.response
                        response_id = response.id

                        yield ChatStreamStartEvent(
                            id=response.id,
                            provider=self.provider_name,
                            model=str(response.model),
                        )

                    elif event.type == "response.output_text.delta":
                        if response_id is None:
                            yield ChatStreamErrorEvent(
                                id=None,
                                code=f"{self.provider_name}_invalid_stream_order",
                                message=(
                                    f"{self.provider_display_name} emitted a text delta "
                                    "before the response start event."
                                ),
                            )
                            return

                        if event.delta:
                            yield ChatStreamDeltaEvent(
                                id=response_id,
                                content=event.delta,
                            )

                    elif event.type == "response.completed":
                        response = event.response

                        if response_id is None:
                            response_id = response.id

                            yield ChatStreamStartEvent(
                                id=response.id,
                                provider=self.provider_name,
                                model=str(response.model),
                            )

                        try:
                            usage = self._normalize_usage(response)
                        except OpenAIProviderError as error:
                            yield ChatStreamErrorEvent(
                                id=response_id,
                                code=f"{self.provider_name}_usage_unavailable",
                                message=str(error),
                            )
                            return

                        yield ChatStreamEndEvent(
                            id=response_id,
                            finish_reason=self._normalize_finish_reason(response),
                            usage=usage,
                        )
                        return

                    elif event.type == "response.incomplete":
                        response = event.response

                        if response_id is None:
                            response_id = response.id

                            yield ChatStreamStartEvent(
                                id=response.id,
                                provider=self.provider_name,
                                model=str(response.model),
                            )

                        try:
                            usage = self._normalize_usage(response)
                        except OpenAIProviderError as error:
                            yield ChatStreamErrorEvent(
                                id=response_id,
                                code=f"{self.provider_name}_response_incomplete",
                                message=str(error),
                            )
                            return

                        yield ChatStreamEndEvent(
                            id=response_id,
                            finish_reason=self._normalize_finish_reason(response),
                            usage=usage,
                        )
                        return

                    elif event.type == "response.failed":
                        response = event.response

                        yield ChatStreamErrorEvent(
                            id=response_id or response.id,
                            code=self._response_error_code(response),
                            message=self._response_error_message(response),
                        )
                        return
            finally:
                await close_async_resource(stream)

        except APIError as error:
            normalized_error = self._normalize_api_error(error)

            yield ChatStreamErrorEvent(
                id=response_id,
                code=normalized_error.code,
                message=normalized_error.message,
            )
            return

    def _normalize_response(
        self,
        response: Response,
    ) -> ChatCompletionResponse:
        """Translate an OpenAI response into a normalized response."""
        self._ensure_successful_response(response)

        content = response.output_text or None
        tool_calls = self._normalize_tool_calls(response)

        if not content and not tool_calls:
            raise OpenAIProviderError(
                f"{self.provider_display_name} returned a response without text or tool calls"
            )

        return ChatCompletionResponse(
            id=response.id,
            provider=self.provider_name,
            model=str(response.model),
            choices=[
                ChatCompletionChoice(
                    index=0,
                    message=ChatMessage(
                        role=ChatRole.ASSISTANT,
                        content=content,
                        tool_calls=tool_calls or None,
                    ),
                    finish_reason=self._normalize_finish_reason(
                        response,
                        has_tool_calls=bool(tool_calls),
                    ),
                )
            ],
            usage=self._normalize_usage(response),
        )

    def _normalize_tool_calls(self, response: Response) -> list[ChatToolCall]:
        """Extract normalized tool calls from OpenAI response output items."""
        calls: list[ChatToolCall] = []
        output_items = getattr(response, "output", None) or []

        for item in output_items:
            if getattr(item, "type", None) != "function_call":
                continue
            raw_arguments = getattr(item, "arguments", "{}")
            try:
                parsed = json.loads(raw_arguments) if raw_arguments else {}
            except (TypeError, ValueError) as exc:
                raise OpenAIProviderError(
                    f"{self.provider_display_name} returned invalid tool call arguments"
                ) from exc
            if not isinstance(parsed, dict):
                raise OpenAIProviderError(
                    f"{self.provider_display_name} tool call arguments must decode to an object"
                )
            calls.append(
                ChatToolCall(
                    id=str(item.call_id),
                    name=str(item.name),
                    arguments=parsed,
                )
            )

        return calls

    @staticmethod
    def _build_tools(tools: list[ChatToolDefinition]) -> list[FunctionToolParam]:
        """Translate normalized tool definitions into OpenAI Responses function tools."""
        result: list[FunctionToolParam] = []
        for tool in tools:
            item: FunctionToolParam = {
                "type": "function",
                "name": tool.name,
                "parameters": tool.parameters,
                "strict": tool.strict if tool.strict is not None else False,
            }
            if tool.description is not None:
                item["description"] = tool.description
            result.append(item)
        return result

    @staticmethod
    def _build_tool_choice(choice: Any) -> Any:
        if isinstance(choice, ChatToolChoiceFunction):
            return {"type": "function", "name": choice.name}
        return choice

    @staticmethod
    def _build_input(
        messages: list[ChatMessage],
    ) -> ResponseInputParam:
        """Translate normalized messages into OpenAI input items."""
        items: ResponseInputParam = []

        for message in messages:
            if message.role == ChatRole.TOOL:
                assert message.tool_call_id is not None
                assert message.content is not None
                output: Any
                if isinstance(message.content, str):
                    output = message.content
                else:
                    output = [
                        OpenAIChatCapability._normalize_content_part(part)
                        for part in message.content
                    ]
                tool_output_item: FunctionCallOutput = {
                    "type": "function_call_output",
                    "call_id": message.tool_call_id,
                    "output": output,
                }
                items.append(tool_output_item)
                continue

            if message.content is not None:
                content: str | list[ResponseInputContentParam]
                if isinstance(message.content, str):
                    content = message.content
                else:
                    content = [
                        OpenAIChatCapability._normalize_content_part(part)
                        for part in message.content
                    ]

                item: EasyInputMessageParam = {
                    "role": OpenAIChatCapability._normalize_role(message.role),
                    "content": content,
                }
                items.append(item)

            if message.tool_calls:
                for call in message.tool_calls:
                    call_item: ResponseFunctionToolCallParam = {
                        "type": "function_call",
                        "call_id": call.id,
                        "name": call.name,
                        "arguments": json.dumps(call.arguments),
                    }
                    items.append(call_item)

        return items

    @staticmethod
    def _normalize_content_part(
        part: ChatContentPart,
    ) -> ResponseInputContentParam:
        """Translate a normalized chat content part into an OpenAI input content item."""
        if isinstance(part, ChatTextContentPart):
            text_item: ResponseInputTextParam = {
                "type": "input_text",
                "text": part.text,
            }
            return text_item

        if isinstance(part, ChatImageContentPart):
            image_url = (
                part.url if part.url is not None else f"data:{part.media_type};base64,{part.data}"
            )
            image_item: ResponseInputImageParam = {
                "type": "input_image",
                "image_url": image_url,
                "detail": part.detail,
            }
            return image_item

        raise OpenAIProviderError(f"Unsupported chat content part: {type(part).__name__}")

    @classmethod
    def _normalize_role(cls, role: ChatRole) -> OpenAIMessageRole:
        """Translate a normalized chat role into an OpenAI role."""
        match role:
            case ChatRole.SYSTEM:
                return "system"

            case ChatRole.USER:
                return "user"

            case ChatRole.ASSISTANT:
                return "assistant"

            case ChatRole.TOOL:
                raise OpenAIProviderError(
                    f"{cls.provider_display_name} tool messages are not supported until "
                    "Trussium tool-call contracts are implemented"
                )

    @classmethod
    def _normalize_usage(cls, response: Response) -> TokenUsage:
        """Translate OpenAI token usage into normalized usage."""
        usage = response.usage

        if usage is None:
            raise OpenAIProviderError(
                f"{cls.provider_display_name} response did not include token usage"
            )

        return TokenUsage(
            input_tokens=usage.input_tokens,
            output_tokens=usage.output_tokens,
            total_tokens=usage.total_tokens,
        )

    @staticmethod
    def _normalize_finish_reason(
        response: Response,
        *,
        has_tool_calls: bool = False,
    ) -> FinishReason:
        """Translate OpenAI response status into a finish reason."""
        if response.status == "completed":
            if has_tool_calls:
                return FinishReason.TOOL_CALL
            return FinishReason.STOP

        if response.status == "incomplete":
            details = response.incomplete_details

            if details is not None:
                if details.reason == "max_output_tokens":
                    return FinishReason.LENGTH

                if details.reason == "content_filter":
                    return FinishReason.CONTENT_FILTER

            return FinishReason.ERROR

        return FinishReason.ERROR

    @classmethod
    def _ensure_successful_response(cls, response: Response) -> None:
        """Reject responses that did not complete or return partial output."""
        if response.status in {"completed", "incomplete"}:
            return

        raise OpenAIProviderError(cls._response_error_message(response))

    @classmethod
    def _response_error_code(cls, response: Response) -> str:
        """Return a stable code for an unsuccessful OpenAI response."""
        if response.error is None or response.error.code is None:
            return f"{cls.provider_name}_response_failed"

        return str(response.error.code)

    @classmethod
    def _response_error_message(cls, response: Response) -> str:
        """Return the provider error message when available."""
        if response.error is None:
            return f"{cls.provider_display_name} response failed"

        return response.error.message

    @classmethod
    def _normalize_api_error(
        cls,
        error: APIError,
    ) -> CapabilityExecutionError:
        """Translate an OpenAI SDK error into a capability error."""
        return CapabilityExecutionError(
            code=cls._api_error_code(error),
            message=cls._api_error_message(error),
            category=cls._api_error_category(error),
        )

    @classmethod
    def _api_error_code(cls, error: APIError) -> str:
        """Translate an OpenAI SDK exception into a stable error code."""
        if isinstance(error, AuthenticationError):
            return f"{cls.provider_name}_authentication_failed"

        if isinstance(error, PermissionDeniedError):
            return f"{cls.provider_name}_permission_denied"

        if isinstance(error, RateLimitError):
            if cls._is_quota_error(error):
                return f"{cls.provider_name}_quota_exceeded"

            return f"{cls.provider_name}_rate_limit_exceeded"

        if isinstance(error, BadRequestError):
            return f"{cls.provider_name}_invalid_request"

        if isinstance(error, APITimeoutError):
            return f"{cls.provider_name}_timeout"

        if isinstance(error, APIConnectionError):
            return f"{cls.provider_name}_connection_failed"

        if isinstance(error, APIStatusError):
            return f"{cls.provider_name}_http_{error.status_code}"

        return f"{cls.provider_name}_api_error"

    @classmethod
    def _api_error_message(cls, error: APIError) -> str:
        """Return a client-safe OpenAI error message."""
        if isinstance(error, AuthenticationError):
            return (
                f"{cls.provider_display_name} authentication failed. Check the configured API key."
            )

        if isinstance(error, PermissionDeniedError):
            if cls.provider_name == "openai":
                return (
                    "The configured OpenAI project does not have permission "
                    "to perform this request."
                )

            return (
                f"The configured {cls.provider_display_name} service does not have "
                "permission to perform this request."
            )

        if isinstance(error, RateLimitError):
            if cls._is_quota_error(error):
                if cls.provider_name != "openai":
                    return (
                        f"{cls.provider_display_name} rejected the request because "
                        "its capacity or quota was exhausted."
                    )

                return (
                    "The configured OpenAI project has no available API "
                    "quota. Check its billing, credits, and usage limits."
                )

            return (
                f"{cls.provider_display_name} temporarily rejected the request "
                "because a rate limit was exceeded."
            )

        if isinstance(error, BadRequestError):
            return f"{cls.provider_display_name} rejected the request as invalid."

        if isinstance(error, APITimeoutError):
            return f"The request to {cls.provider_display_name} timed out."

        if isinstance(error, APIConnectionError):
            return f"Trussium could not connect to {cls.provider_display_name}."

        if isinstance(error, APIStatusError):
            return f"{cls.provider_display_name} returned HTTP status {error.status_code}."

        return f"An unexpected {cls.provider_display_name} API error occurred."

    @classmethod
    def _api_error_category(
        cls,
        error: APIError,
    ) -> CapabilityErrorCategory:
        """Classify an OpenAI SDK exception independently of HTTP."""
        if isinstance(error, AuthenticationError):
            return CapabilityErrorCategory.UPSTREAM_AUTHENTICATION

        if isinstance(error, PermissionDeniedError):
            return CapabilityErrorCategory.UPSTREAM_PERMISSION

        if isinstance(error, RateLimitError):
            if cls._is_quota_error(error):
                return CapabilityErrorCategory.QUOTA_EXCEEDED

            return CapabilityErrorCategory.RATE_LIMITED

        if isinstance(error, BadRequestError):
            return CapabilityErrorCategory.INVALID_REQUEST

        if isinstance(error, APITimeoutError):
            return CapabilityErrorCategory.UPSTREAM_TIMEOUT

        if isinstance(error, APIConnectionError):
            return CapabilityErrorCategory.UPSTREAM_CONNECTION

        return CapabilityErrorCategory.UPSTREAM_FAILURE

    @classmethod
    def _is_quota_error(cls, error: APIError) -> bool:
        """Determine whether a rate-limit error represents exhausted quota."""
        provider_code = cls._provider_error_code(error)

        if provider_code in {
            "billing_hard_limit_reached",
            "insufficient_quota",
        }:
            return True

        message = str(error).lower()

        return "quota" in message or "billing" in message

    @staticmethod
    def _provider_error_code(error: APIError) -> str | None:
        """Extract the provider's error code when available."""
        if not isinstance(error, APIStatusError):
            return None

        body = error.body

        if not isinstance(body, Mapping):
            return None

        code = body.get("code")

        if isinstance(code, str):
            return code

        nested_error = body.get("error")

        if isinstance(nested_error, Mapping):
            nested_code = nested_error.get("code")

            if isinstance(nested_code, str):
                return nested_code

        return None
