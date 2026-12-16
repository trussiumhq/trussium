"""Durable, best-effort delivery of metadata-only model usage events."""

from __future__ import annotations

import asyncio
import json
import logging
import sqlite3
import time
from collections.abc import Awaitable, Callable
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote
from uuid import uuid4

import httpx

logger = logging.getLogger(__name__)
_METADATA_TOKEN_URL = (
    "http://metadata.google.internal/computeMetadata/v1/"
    "instance/service-accounts/default/identity?audience={audience}&format=full"
)
_MAX_PENDING_EVENTS = 100_000


class UsageEventOutbox:
    """Persist usage events before asynchronous delivery to a control plane."""

    def __init__(self, path: str) -> None:
        if not path or path == ":memory:":
            raise ValueError("usage export outbox must use a persistent database path")
        self.path = str(Path(path).expanduser())
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS pending_usage_events (
                    event_id TEXT PRIMARY KEY,
                    payload TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    next_attempt_at REAL NOT NULL DEFAULT 0
                )"""
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS pending_usage_events_delivery "
                "ON pending_usage_events(next_attempt_at, created_at)"
            )

    def enqueue(
        self,
        *,
        provider: str,
        model: str,
        outcome: str,
        token_provenance: str,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        total_tokens: int | None = None,
    ) -> str:
        """Write one payload-only-free event to the durable local queue."""
        if token_provenance not in {"reported", "estimated", "unknown"}:
            raise ValueError("invalid token provenance")
        if token_provenance == "unknown":
            input_tokens = output_tokens = total_tokens = None
        event_id = str(uuid4())
        payload: dict[str, Any] = {
            "eventId": event_id,
            "occurredAt": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "provider": provider,
            "model": model,
            "outcome": outcome,
            "tokenProvenance": token_provenance,
        }
        if token_provenance != "unknown":
            payload.update(
                inputTokens=input_tokens,
                outputTokens=output_tokens,
                totalTokens=total_tokens,
            )
        with self._connect() as connection:
            pending = connection.execute("SELECT COUNT(*) FROM pending_usage_events").fetchone()[0]
            if pending >= _MAX_PENDING_EVENTS:
                raise RuntimeError("usage export outbox is full")
            connection.execute(
                "INSERT INTO pending_usage_events(event_id, payload, created_at) VALUES (?, ?, ?)",
                (event_id, json.dumps(payload, separators=(",", ":")), time.time()),
            )
        return event_id

    def next_pending(self, now: float | None = None) -> tuple[str, str, int] | None:
        """Read the oldest event whose retry delay has elapsed."""
        with self._connect() as connection:
            row = connection.execute(
                """SELECT event_id, payload, attempts FROM pending_usage_events
                   WHERE next_attempt_at <= ? ORDER BY created_at LIMIT 1""",
                (now if now is not None else time.time(),),
            ).fetchone()
        return (str(row[0]), str(row[1]), int(row[2])) if row else None

    def delivered(self, event_id: str) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM pending_usage_events WHERE event_id = ?", (event_id,))

    def retry(self, event_id: str, attempts: int, now: float | None = None) -> None:
        delay = min(60.0, 2.0 ** min(attempts, 6))
        with self._connect() as connection:
            connection.execute(
                """UPDATE pending_usage_events SET attempts = ?, next_attempt_at = ?
                   WHERE event_id = ?""",
                (attempts + 1, (now if now is not None else time.time()) + delay, event_id),
            )

    def pending_count(self) -> int:
        with self._connect() as connection:
            return int(
                connection.execute("SELECT COUNT(*) FROM pending_usage_events").fetchone()[0]
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=2.0)
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("PRAGMA synchronous=FULL")
        return connection


class UsageEventPublisher:
    """Retry outbox delivery with Google workload identity and bounded backoff."""

    def __init__(
        self,
        outbox: UsageEventOutbox,
        *,
        endpoint: str,
        audience: str,
        client: httpx.AsyncClient | None = None,
        token_provider: Callable[[str], Awaitable[str]] | None = None,
    ) -> None:
        self.outbox = outbox
        self.endpoint = endpoint
        self.audience = audience
        self._client = client or httpx.AsyncClient(timeout=5.0)
        self._owns_client = client is None
        self._token_provider = token_provider or self._metadata_token
        self._stop = asyncio.Event()

    async def run(self) -> None:
        """Deliver pending entries until shutdown; failures never escape the loop."""
        try:
            while not self._stop.is_set():
                pending = self.outbox.next_pending()
                if pending is None:
                    await self._wait(1.0)
                    continue
                event_id, payload, attempts = pending
                try:
                    token = await self._token_provider(self.audience)
                    response = await self._client.post(
                        self.endpoint,
                        content=payload,
                        headers={
                            "Authorization": f"Bearer {token}",
                            "Content-Type": "application/json",
                        },
                    )
                    if response.status_code in {200, 202}:
                        self.outbox.delivered(event_id)
                        continue
                    logger.warning(
                        "Usage event export deferred",
                        extra={"status_code": response.status_code},
                    )
                except Exception as error:
                    logger.warning(
                        "Usage event export deferred",
                        extra={"error_type": type(error).__name__},
                    )
                self.outbox.retry(event_id, attempts)
        finally:
            if self._owns_client:
                await self._client.aclose()

    async def stop(self) -> None:
        """Request an orderly publisher shutdown."""
        self._stop.set()

    async def _wait(self, seconds: float) -> None:
        with suppress(TimeoutError):
            await asyncio.wait_for(self._stop.wait(), timeout=seconds)

    async def _metadata_token(self, audience: str) -> str:
        response = await self._client.get(
            _METADATA_TOKEN_URL.format(audience=quote(audience, safe="")),
            headers={"Metadata-Flavor": "Google"},
        )
        response.raise_for_status()
        token = response.text.strip()
        if not token:
            raise ValueError("Google metadata server returned an empty identity token")
        return token
