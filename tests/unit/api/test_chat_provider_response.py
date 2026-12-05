"""Safe chat HTTP outcomes for malformed Ollama-compatible responses."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from openai import InternalServerError

from tests.unit.providers.ollama.test_chat import create_adapter
from tests.unit.providers.openai.test_chat import (
    FakeIncompleteDetails,
    FakeResponse,
    FakeResponseError,
    FakeResponsesResource,
    FakeUsage,
    create_sdk_http_response,
)
from trussium.app import create_application
from trussium.config import Settings

_USAGE = FakeUsage(input_tokens=7, output_tokens=8, total_tokens=15)


class _CountingResponses(FakeResponsesResource):
    calls: int = 0

    async def create(self, **kwargs: object) -> object:
        self.calls += 1
        return await super().create(**kwargs)


@pytest.mark.parametrize(
    ("upstream", "error", "status_code", "code"),
    [
        pytest.param(
            FakeResponse(
                id="synthetic-no-output",
                model="synthetic-model",
                output_text="",
                usage=_USAGE,
                status="incomplete",
                incomplete_details=FakeIncompleteDetails("max_output_tokens"),
            ),
            None,
            502,
            "chat_provider_response_invalid",
            id="no-visible-output",
        ),
        pytest.param(
            FakeResponse(
                id="synthetic-no-usage", model="synthetic-model", output_text="OK", usage=None
            ),
            None,
            502,
            "chat_provider_response_invalid",
            id="missing-usage",
        ),
        pytest.param(
            FakeResponse(
                id="synthetic-failed",
                model="synthetic-model",
                output_text="",
                usage=_USAGE,
                status="failed",
                error=FakeResponseError("raw-provider-code", "private-fixture-detail"),
            ),
            None,
            502,
            "chat_provider_response_invalid",
            id="raw-details-not-shared",
        ),
        pytest.param(
            FakeResponse(
                id="synthetic-valid", model="synthetic-model", output_text="OK", usage=_USAGE
            ),
            None,
            200,
            None,
            id="valid-response",
        ),
        pytest.param(
            None,
            InternalServerError(
                "private-fixture-detail",
                response=create_sdk_http_response(status_code=500),
                body=None,
            ),
            502,
            "ollama_http_500",
            id="existing-typed-http-failure",
        ),
    ],
)
def test_chat_http_boundary_preserves_stable_provider_outcomes(
    upstream: FakeResponse | None,
    error: Exception | None,
    status_code: int,
    code: str | None,
) -> None:
    """Map unusable results without changing valid text, typed errors, or retries."""
    resource = _CountingResponses(response=upstream, error=error)
    app = create_application(settings=Settings(), chat_capability=create_adapter(resource))
    with TestClient(app) as client:
        response = client.post(
            "/v1/chat/completions",
            json={
                "model": "synthetic-model",
                "messages": [{"role": "user", "content": "Reply with exactly OK."}],
            },
        )

    assert response.status_code == status_code
    assert resource.calls == 1
    if code is None:
        assert response.json()["choices"][0]["message"]["content"] == "OK"
    else:
        assert response.json()["detail"]["code"] == code
        assert "private-fixture-detail" not in response.text
        assert "raw-provider-code" not in response.text
