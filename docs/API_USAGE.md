# API usage examples

For the complete production endpoint and operational contract, see the
[Production API Reference](API_REFERENCE.md).

These examples call a self-hosted Trussium runtime. Start it locally with
`trussium serve`; its default address is `http://127.0.0.1:9000`. Replace that
address with a private service URL when running in your own network.

## Health and capability discovery

```bash
curl http://127.0.0.1:9000/health/ready
curl http://127.0.0.1:9000/v1/capabilities/availability
```

## Chat completion over HTTP

```bash
curl http://127.0.0.1:9000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gpt-4.1-mini",
    "messages": [{"role": "user", "content": "Hello from Trussium"}]
  }'
```

The configured provider must support the requested model. Do not place provider
credentials in requests; configure them in the runtime environment instead.

### Multimodal vision input

`messages[].content` accepts either a plain string or a non-empty list of
normalized `text` and `image` parts (using an `http://`/`https://` `url` or
base64 `data` with `media_type`):

```bash
curl http://127.0.0.1:9000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "gpt-4.1-mini",
    "messages": [
      {
        "role": "user",
        "content": [
          {"type": "text", "text": "What is shown in this screenshot?"},
          {"type": "image", "data": "<base64-png>", "media_type": "image/png", "detail": "high"}
        ]
      }
    ]
  }'
```

### Tool calling and tool results

Pass function `tools` on `POST /v1/chat/completions`, inspect `choices[0].message.tool_calls`
when `finish_reason` is `"tool_call"`, and send results back with `role: "tool"` and
`tool_call_id` (supporting both plain strings and multimodal text/image parts):

The optional `tool_choice` field accepts `"auto"`, `"none"`, `"required"`, or a named
function object such as `{"type":"function","name":"read_file"}`. A named choice
must match one of the supplied tools and asks the configured provider to invoke that
function before returning a normal answer. Provider/model support for tool calling is
still required. A choice requests a tool call from the provider; it does not execute
the tool itself. Callers should execute only a returned structured `tool_calls`
entry and send its result back as a `role: "tool"` message. If a provider returns
tool-shaped JSON as ordinary text, treat it as text unless the client has an
explicit, validated compatibility parser.

```json
{
  "model": "gpt-4.1-mini",
  "tools": [
    {
      "name": "read_file",
      "description": "Read a file from the workspace",
      "parameters": {
        "type": "object",
        "properties": {"path": {"type": "string"}},
        "required": ["path"]
      }
    }
  ],
  "messages": [
    {"role": "user", "content": "Read README.md"},
    {
      "role": "assistant",
      "tool_calls": [{"id": "call_1", "name": "read_file", "arguments": {"path": "README.md"}}]
    },
    {"role": "tool", "tool_call_id": "call_1", "content": "# Trussium"}
  ]
}
```

## Provider examples

Trussium keeps provider adapters behind one normalized API. Use the built-in
OpenAI-compatible boundary for OpenAI or a compatible endpoint such as vLLM:

```bash
export TRUSSIUM_PROVIDER__NAME=openai
export TRUSSIUM_PROVIDER__BASE_URL=https://api.openai.com/v1
export TRUSSIUM_PROVIDER__API_KEY=replace-with-a-secret
```

For a private vLLM deployment, point the same boundary at its reachable URL:

```bash
export TRUSSIUM_PROVIDER__NAME=openai
export TRUSSIUM_PROVIDER__BASE_URL=http://vllm.internal:8000/v1
export TRUSSIUM_PROVIDER__API_KEY=replace-with-a-secret
```

For Ollama, use its OpenAI-compatible endpoint:

```bash
export TRUSSIUM_PROVIDER__NAME=ollama
export TRUSSIUM_PROVIDER__BASE_URL=http://127.0.0.1:11434/v1
```

For Google Gemini (with [`trussium-provider-gemini`](https://github.com/trussiumhq/trussium-provider-gemini) installed):

```bash
export TRUSSIUM_PROVIDER__NAME=gemini
export GEMINI_API_KEY=replace-with-a-secret
```

To route across local Ollama and cloud Gemini/OpenAI simultaneously from one `trussium serve` process (e.g. `qwen2.5-coder:7b` → Ollama, `gemini-3.5-flash-lite` → Gemini, or explicit `ollama/<model>`, `gemini/<model>`, `openai/<model>` prefixes):

```bash
export TRUSSIUM_PROVIDER__NAME=auto
export GEMINI_API_KEY=replace-with-a-secret
```

The standalone [`trussium-provider-anthropic`](https://github.com/trussiumhq/trussium-provider-anthropic)
adapter translates Anthropic Messages into the normalized chat contract. It
must be installed and explicitly registered by the embedding application; it
does not install or host Anthropic.

## Python SDK

```python
from trussium_sdk import TrussiumClient

with TrussiumClient("http://127.0.0.1:9000") as client:
    print(client.readiness())
    print(client.capabilities())
    completion = client.complete(
        {
            "model": "gpt-4.1-mini",
            "messages": [{"role": "user", "content": "Hello from Trussium"}],
        }
    )
```

Install with `pip install trussium-sdk`; the independent package calls the
runtime and does not install or host it.

## Translation

```bash
curl http://127.0.0.1:9000/v1/translations \
  -H 'Content-Type: application/json' \
  -H 'X-Request-ID: translation-123' \
  -d '{"model":"translator","input":["Hello world"],"source_language":"en","target_language":"fr"}'
```

The runtime must have a registered translation provider, such as the
self-hosted [LibreTranslate adapter](https://github.com/trussiumhq/trussium-provider-libretranslate).

## Troubleshooting responses

Check the response status before debugging provider details:

| Status | First action |
| --- | --- |
| `200` | Inspect the normalized response or stream events. |
| `400` / `422` | Validate the request shape, required fields, and model name. |
| `404` | Confirm the endpoint path and capability is enabled. |
| `503` | Check provider configuration, credentials, network reachability, and readiness. |
| `504` | Review runtime provider or stream-idle deadlines and upstream latency. |

Collect the `X-Request-ID` response header and matching structured logs for
correlation. Do not include credentials, prompts, provider payloads, or raw
exception text in tickets.
