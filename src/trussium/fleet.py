"""Multi-node fleet registry, load-aware scheduling, and adaptive model routing."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field


@dataclass
class FleetNode:
    """Represents a remote or local workstation node running an MCP sandbox."""

    node_id: str
    mcp_url: str
    token: str = ""
    tags: list[str] = field(default_factory=list)
    policy: str = "ask-first"
    load_1m: float = 0.0
    cpu_count: int = 1
    gpu_name: str | None = None
    online: bool = True
    error_rate: float = 0.0
    avg_latency_ms: float = 0.0

    @property
    def normalized_load(self) -> float:
        """Return 1-minute load normalized by CPU count."""
        return self.load_1m / max(1, self.cpu_count)


class FleetRegistry:
    """In-memory registry of fleet workstation nodes with load-aware selection."""

    def __init__(self) -> None:
        self._nodes: dict[str, FleetNode] = {}

    def register(self, node: FleetNode) -> None:
        self._nodes[node.node_id] = node

    def unregister(self, node_id: str) -> bool:
        return self._nodes.pop(node_id, None) is not None

    def get(self, node_id: str) -> FleetNode | None:
        return self._nodes.get(node_id)

    def list_nodes(self) -> list[FleetNode]:
        return list(self._nodes.values())

    def select_best_node(
        self,
        *,
        required_tags: list[str] | None = None,
        prefer_gpu: bool = False,
    ) -> FleetNode | None:
        """Select the healthiest online node with lowest normalized load and error rate."""
        candidates = [n for n in self._nodes.values() if n.online]
        if required_tags:
            req = set(required_tags)
            candidates = [n for n in candidates if req.issubset(set(n.tags))]
        if not candidates:
            return None

        def _score(node: FleetNode) -> tuple[int, float, float, float]:
            gpu_penalty = 0 if (not prefer_gpu or node.gpu_name) else 1
            return (gpu_penalty, node.error_rate, node.normalized_load, node.avg_latency_ms)

        return min(candidates, key=_score)


class AdaptiveModelRouter:
    """Tracks rolling model latency and errors to pick the healthiest fallback."""

    def __init__(self, *, window: int = 20, max_error_rate: float = 0.25) -> None:
        self._window = window
        self._max_error_rate = max_error_rate
        self._outcomes: dict[str, deque[tuple[bool, float]]] = {}

    def record(self, model: str, *, ok: bool, latency_ms: float) -> None:
        buf = self._outcomes.setdefault(model, deque(maxlen=self._window))
        buf.append((ok, latency_ms))

    def stats(self, model: str) -> tuple[float, float]:
        """Return (error_rate, avg_latency_ms) for a model."""
        buf = self._outcomes.get(model)
        if not buf:
            return (0.0, 0.0)
        errors = sum(1 for ok, _ in buf if not ok)
        avg_lat = sum(lat for _, lat in buf) / len(buf)
        return (errors / len(buf), avg_lat)

    def choose(self, candidates: list[str]) -> str | None:
        """Choose the best candidate model below max_error_rate, or lowest error rate."""
        if not candidates:
            return None
        healthy = [m for m in candidates if self.stats(m)[0] <= self._max_error_rate]
        pool = healthy or candidates
        return min(pool, key=lambda m: self.stats(m))
