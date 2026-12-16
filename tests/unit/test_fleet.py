from __future__ import annotations

from trussium.fleet import AdaptiveModelRouter, FleetNode, FleetRegistry


def test_fleet_registry_select_best_node() -> None:
    reg = FleetRegistry()
    reg.register(
        FleetNode(
            node_id="cpu-1",
            mcp_url="http://10.0.0.2:8080/v1/mcp",
            tags=["linux"],
            load_1m=2.0,
            cpu_count=4,
        )
    )
    reg.register(
        FleetNode(
            node_id="gpu-1",
            mcp_url="http://10.0.0.3:8080/v1/mcp",
            tags=["linux", "gpu"],
            load_1m=0.5,
            cpu_count=8,
            gpu_name="RTX 4090",
        )
    )
    best = reg.select_best_node(required_tags=["linux"], prefer_gpu=True)
    assert best is not None
    assert best.node_id == "gpu-1"


def test_adaptive_model_router_avoids_degraded_model() -> None:
    router = AdaptiveModelRouter(window=4, max_error_rate=0.25)
    for _ in range(4):
        router.record("model-a", ok=False, latency_ms=1200.0)
        router.record("model-b", ok=True, latency_ms=180.0)

    assert router.choose(["model-a", "model-b"]) == "model-b"
