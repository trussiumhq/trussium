# Strict chat completion: private design and offline proof

**Status: no endpoint or SDK contract.** This design separates one Core
capability dispatch from one outbound completion request. Neither proves
exactly-once provider execution or a billable token total. Do not opt callers
into `/v1/chat/completions/single-attempt` until both controls are verified.

## What exists today

- In the [chat handler](../src/trussium/api/chat.py), the existing non-streaming route can try multiple model IDs
  within each routed provider, then change providers. The registry path instead
  uses [CapabilityExecutionPipeline](../src/trussium/capabilities/execution.py),
  which can repeat its middleware chain and
  callback when its application-level retry policy allows it. A single API
  request can therefore invoke the adapter more than once in either topology.
- One OpenAI or Ollama adapter invocation can in turn send more than once. With
  the pinned SDK and a fake retryable response the default sends three times.
  Zero SDK retries sends once with the no-redirect fake transport, but a
  redirect-following transport still sends twice. Pluggable adapters and
  intermediate gateways need their own explicit guarantees.
- A request ID is correlation, not idempotency. The current idempotency store
  caches successful responses only, in one process, and cannot prove that an
  ambiguous prior request was never executed or billed.

## Proposed release gates

1. Keep the API opt-in and non-streaming. Reuse the existing chat payload and
   response models, normalization, authenticated `chat` capability and
   application rate/quota/audit middleware. Resolve the authorized model alias
   exactly once. Tool declarations and previously returned tool results are
   input data only; never call a tool executor or replay an action. Do not use
   the legacy endpoint as a fallback. Start without `Idempotency-Key` support
   for this mode rather than sharing the legacy success-cache namespace.
2. In provider routing, make a request-local selection/dispatch boundary that
   honors the identity's allowed providers, circuit state and approved health
   evidence. If no eligible provider remains or provider provenance cannot be
   established, return a typed unavailable result with zero dispatches. Do not
   fall through to the app's unrelated default capability. In the registry
   pipeline, expose request-local no-retry dispatch with the same middleware,
   timeout and context, not a different handler or a global policy change.
   Keep cancellation terminal. The current global router retry budget of one
   still reports a `fallback` that did not happen; do not reuse that accounting
   as a one-dispatch mode. Keep usage and routing observations distinct and
   avoid counting a single response more than once.
3. Require an explicit, app-owned adapter contract for non-retrying completion.
   Built-in OpenAI/Ollama must use a verified transport with SDK retries,
   transport retries and redirect following disabled **for the opt-in only**.
   Audit gateways for resend behavior. Propagate the guarantee through logging,
   timeout, and provider wrappers; unknown/custom adapters fail closed. Never
   assume a plugin, model name, or default provider implies compliance.
4. Prove cases offline before enabling the route: invalid requests, missing auth,
   already-exhausted rate/quota, unsupported adapters and exhausted routing
   must produce zero sends; an
   authorized supported call can send at most one, including error, cancellation,
   and retry-enabled configurations. Compare fake transport sends as well as
   Core dispatches. Confirm success uses the same schema and reported usage;
   show unknown usage on an ambiguous failure, not zero. Verify legacy routing,
   streaming, aliases, retries and response shapes unchanged. Client must stop
   on an unavailable/unknown response, not retry through legacy silently.

The [test fixture](../tests/unit/api/test_chat_dispatch_boundary_proof.py)
uses only an in-process
ASGI client, fake Core callbacks and a fake SDK transport. It compares legacy
router and pipeline dispatch counts, cancellation, composition-wide limits,
and outbound mock sends. It does not expose or exercise a proposed new route.

## Fresh transport lifetime proof

The [standalone adapter fixture](../tests/unit/api/test_chat_opt_in_transport_lifetime_proof.py)
never runs through the application. It uses the exact OpenAI and Ollama chat
adapters and a fresh HTTPX2 owner with SDK retries, HTTP transport retries,
redirects and transport environment resolution disabled. The proof returns the
existing normalized result and closes the owner once after success, a rejected
request, constructor failure, or cancellation. The cancellation case yields
inside closure under a cancelled AnyIO scope; only the cleanup is shielded.
Unknown adapters and streaming are rejected before creating a transport.

Do not implement this as a short-lived `with_options(max_retries=0)` fork of
the existing SDK client. A fork still uses the legacy HTTP client, and closing
the fork closes the legacy transport. Conversely, two concurrent fixture
calls each own a separate transport and leave the legacy client open. Keep
one owner for the HTTP client; entering both SDK and HTTP client contexts can
run transport cleanup twice. A separate opt-in pool might later reduce per-call
connection setup overhead, but would need its own lifecycle proof.

This does not establish production configuration parity. The SDK reads
ambient OpenAI settings even when the HTTP transport has `trust_env=False`;
the fake test shows a synthetic `OPENAI_CUSTOM_HEADERS` value still reaches
it. Before adoption, define explicit, approved credentials, org/project
headers, endpoint and TLS/proxy policy, and fail closed where those cannot be
preserved. Unknown/custom/Gemini/auto compositions are not covered by this
proof. Verify any gateway and keep Core routing, policy wrappers, accounting,
and deadlines intact. No endpoint or deployment has changed.
