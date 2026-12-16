# Usage metering and token accounting

The runtime keeps bounded, process-local aggregates for chat and embeddings requests. Aggregates are keyed by the active tenant/project/application identity scope (or `-:-:-` when no identity is available) and include request count, input tokens, output tokens, total tokens, and `unknown_usage_requests`.

The meter is available to application integrations as `app.state.usage_meter` and deliberately stores no prompts, responses, credentials, or request bodies. A completed stream records its normalized end-event usage. If a stream fails or is interrupted, it increments the request count and `unknown_usage_requests` without claiming zero tokens. A completed end event can also omit usage; that is recorded as unknown. Treat token totals as incomplete when `unknown_usage_requests` is nonzero.

Token quotas are checked when normalized usage is recorded. Because the provider may already have performed and billed the work, the meter retains actual reported usage even when the response is rejected for exceeding the quota. Streaming quota rejection is sent as a terminal `error` SSE event rather than terminating the connection without an explanation.

Counters are in-memory and reset on process restart. Export, durable retention, quotas, and billing remain separate governance features.
