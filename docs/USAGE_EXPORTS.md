# Usage exports

The runtime exposes the provider-neutral `UsageExporter` protocol for integrations that need bounded usage snapshots. Pass an exporter to `UsageMeter(exporter=...)`; its `export(snapshot)` method receives an immutable mapping keyed by the existing identity bucket.

## Optional durable workspace usage export

For the Trussium Cloud API usage ledger, the runtime also has an opt-in event outbox. It records successful chat completions (streaming and non-streaming) and embeddings as metadata-only events, then delivers them in the background to `POST /internal/v1/usage-events`. The endpoint derives workspace ownership from the authenticated Google workload identity; the runtime must not send a workspace ID.

Configure all three settings to enable it:

```dotenv
TRUSSIUM_USAGE_EXPORT__ENDPOINT=https://api.example.test/internal/v1/usage-events
TRUSSIUM_USAGE_EXPORT__AUDIENCE=https://api.example.test
TRUSSIUM_USAGE_EXPORT__OUTBOX_PATH=/var/lib/trussium/usage-outbox.sqlite
```

The endpoint and audience must share an origin. The sender obtains a short-lived Google ID token from the Google metadata server, so this transport requires a Google Cloud workload identity with permission to invoke the API. The API must separately map that service account email to a provisioned workspace. Never use a browser token or static service-account key for this integration.

The SQLite outbox uses full synchronous writes, retries failed delivery with capped exponential backoff, and removes an event only after HTTP 200 or 202. It is bounded to 100,000 pending events; if it fills or local persistence fails, export is skipped and model execution continues. The event carries provider, model, outcome, token-count provenance, and token totals only. It contains no prompts, responses, API keys, or tenant identifiers. Events are reporting data; this integration does not implement billing or quota enforcement.

**The outbox path must be on durable storage.** A container's writable layer or Cloud Run's local filesystem can be discarded when an instance stops and is not sufficient for guaranteed delivery. For Kubernetes, use a persistent volume per runtime instance. For ephemeral/serverless runtime deployments, use a managed durable queue or persistent outbox service before enabling this feature; the current local SQLite outbox is not a durability guarantee for Cloud Run. Do not point multiple runtime replicas at one SQLite file or network filesystem.

Export is disabled by default. If the API is unavailable, events remain queued and are retried. Monitor the runtime logs and outbox size, and do not treat the API ledger as billing-grade usage until provider pricing, reconciliation, and delivery guarantees are validated.

## Snapshot exporter boundary

The `UsageExporter` snapshots are optional and process-local. Export failures are intentionally isolated from request execution, and snapshots contain counters only—not prompts, responses, credentials, billing rules, or hosted-service dependencies. The event outbox is separate from the snapshot exporter and stores durable individual successful request records when explicitly enabled.
