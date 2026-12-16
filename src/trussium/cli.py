"""Command-line interface for the Trussium runtime."""

import argparse
import json
import re
from collections.abc import Sequence

import httpx
from pydantic import ValidationError

from trussium import __version__
from trussium.__main__ import main as serve_runtime
from trussium.config.settings import get_settings
from trussium.providers import validate_provider_name

_PROVIDER_HEALTH_STATUSES = frozenset({"ok", "degraded", "unavailable", "unknown"})
_PROVIDER_HEALTH_REASONS = frozenset(
    {
        "health_not_reported",
        "health_timeout",
        "health_check_failed",
        "provider_not_configured",
        "provider_authentication_failed",
        "provider_permission_denied",
        "provider_rate_limited",
        "provider_timeout",
        "provider_unreachable",
        "model_unavailable",
        "provider_check_failed",
    }
)
_STABLE_REASON_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,63}")


def main(arguments: Sequence[str] | None = None) -> None:
    """Run the Trussium command-line interface."""
    parser = argparse.ArgumentParser(
        prog="trussium",
        description="Operate a Trussium runtime.",
        epilog="Runtime and Kubernetes administration are intentionally separate concerns.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=__version__,
        help="print the installed runtime version and exit",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("serve", help="start the runtime server")
    config = commands.add_parser("config", help="inspect runtime configuration")
    config_subcommands = config.add_subparsers(dest="config_command", required=True)
    config_subcommands.add_parser("validate", help="validate settings without starting the server")
    health = commands.add_parser("health", help="check runtime readiness")
    health.add_argument("--url", default="http://127.0.0.1:9000", help="runtime base URL")
    capabilities = commands.add_parser(
        "capabilities", help="list publicly advertised capability metadata"
    )
    capabilities.add_argument("--url", default="http://127.0.0.1:9000", help="runtime base URL")
    diagnostics = commands.add_parser(
        "diagnostics", help="collect bounded runtime, provider, and capability health"
    )
    diagnostics.add_argument("--url", default="http://127.0.0.1:9000", help="runtime base URL")
    diagnostics.add_argument(
        "--provider", help="limit the provider health report to one provider name"
    )
    diagnostics.add_argument(
        "--format",
        choices=("json", "text"),
        default="json",
        help="output format (default: json)",
    )
    commands.add_parser("version", help="print the installed runtime version")
    provider_cmd = commands.add_parser("provider", help="manage pluggable provider packages")
    provider_sub = provider_cmd.add_subparsers(dest="provider_command", required=True)
    provider_sub.add_parser("list", help="list installed trussium.providers entry points")
    p_install = provider_sub.add_parser("install", help="install a provider plugin package")
    p_install.add_argument("name", help="provider name (e.g. anthropic) or package name")
    p_uninstall = provider_sub.add_parser("uninstall", help="uninstall a provider plugin package")
    p_uninstall.add_argument("name", help="provider name (e.g. anthropic) or package name")
    parsed = parser.parse_args(arguments)

    if parsed.command == "serve":
        serve_runtime()
        return
    if parsed.command == "config":
        _validate_configuration()
        return
    if parsed.command == "health":
        _health(parsed.url)
        return
    if parsed.command == "capabilities":
        _capabilities(parsed.url)
        return
    if parsed.command == "diagnostics":
        _diagnostics(parsed.url, provider=parsed.provider, output_format=parsed.format)
        return
    if parsed.command == "provider":
        _provider_command(parsed.provider_command, getattr(parsed, "name", None))
        return
    print(__version__)


def _provider_package_name(name: str) -> str:
    cleaned = name.strip()
    if cleaned.startswith("trussium-provider-"):
        return cleaned
    return f"trussium-provider-{cleaned}"


def _provider_command(action: str, name: str | None) -> None:
    import importlib.metadata
    import subprocess
    import sys

    if action == "list":
        eps = sorted(
            importlib.metadata.entry_points(group="trussium.providers"),
            key=lambda e: e.name,
        )
        print(json.dumps({"providers": [{"name": ep.name, "value": ep.value} for ep in eps]}))
        return
    if not name:
        raise SystemExit(2)
    pkg = _provider_package_name(name)
    if action == "install":
        subprocess.run([sys.executable, "-m", "pip", "install", pkg], check=True)
        return
    if action == "uninstall":
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", pkg], check=True)
        return
    raise SystemExit(2)


def _validate_configuration() -> None:
    try:
        get_settings()
    except ValidationError:
        raise SystemExit(2) from None
    print("Configuration is valid.")


def _health(url: str) -> None:
    try:
        response = httpx.get(f"{url.rstrip('/')}/health/ready", timeout=5)
        response.raise_for_status()
    except httpx.HTTPError:
        raise SystemExit(1) from None
    print("Runtime is ready.")


def _capabilities(url: str) -> None:
    try:
        response = httpx.get(f"{url.rstrip('/')}/v1/capabilities", timeout=5)
        response.raise_for_status()
        payload = response.json()
    except (httpx.HTTPError, ValueError):
        raise SystemExit(1) from None
    print(json.dumps(payload, sort_keys=True))


def _diagnostics(url: str, *, provider: str | None = None, output_format: str = "json") -> None:
    """Print bounded health reports without exposing runtime configuration."""
    base_url = url.rstrip("/")
    endpoints = {
        "readiness": "/health/ready",
        "components": "/health/components",
        "providers": "/v1/providers/health",
        "capabilities": "/v1/capabilities/availability",
    }
    reports: dict[str, object] = {}
    failed = False
    for name, path in endpoints.items():
        try:
            response = httpx.get(f"{base_url}{path}", timeout=5)
            response.raise_for_status()
            payload = response.json()
            if name == "providers" and provider is not None:
                payload = _filter_provider_report(payload, provider)
            if name == "providers":
                payload = _sanitize_provider_report(payload)
            reports[name] = payload
        except (httpx.HTTPError, ValueError):
            reports[name] = {"status": "unavailable"}
            failed = True
    if output_format == "text":
        for name, report in reports.items():
            status = (
                report.get("status", "unavailable") if isinstance(report, dict) else "unavailable"
            )
            print(f"{name}: {status}")
            if isinstance(report, dict):
                items = (
                    report.get("providers")
                    or report.get("components")
                    or report.get("capabilities")
                )
                if isinstance(items, list):
                    for item in items:
                        if not isinstance(item, dict) or "name" not in item:
                            continue
                        if name == "providers":
                            detail = _format_provider_detail(item)
                            if detail is None:
                                continue
                            print(f"  {detail}")
                            continue
                        detail = f"{item['name']}: {item.get('status', 'unknown')}"
                        if item.get("reason"):
                            detail += f" ({item['reason']})"
                        print(f"  {detail}")
    else:
        print(json.dumps(reports, sort_keys=True))
    if failed:
        raise SystemExit(1)


def _format_provider_detail(item: dict[str, object]) -> str | None:
    """Format only bounded, stable provider diagnostic fields."""
    name = item.get("name")
    try:
        if not isinstance(name, str):
            return None
        validate_provider_name(name)
    except ValueError:
        return None

    raw_status = item.get("status")
    status = (
        raw_status
        if isinstance(raw_status, str) and raw_status in _PROVIDER_HEALTH_STATUSES
        else "unknown"
    )
    detail = f"{name}: {status}"

    reason = item.get("reason")
    if isinstance(reason, str) and _STABLE_REASON_PATTERN.fullmatch(reason):
        stable_reason = reason if reason in _PROVIDER_HEALTH_REASONS else "health_check_failed"
        detail += f" ({stable_reason})"
    return detail


def _filter_provider_report(payload: object, provider: str) -> object:
    """Filter a provider report while preserving the bounded response shape."""
    if not isinstance(payload, dict) or not isinstance(payload.get("providers"), list):
        return payload
    return {
        **payload,
        "providers": [
            item
            for item in payload["providers"]
            if isinstance(item, dict) and item.get("name") == provider
        ],
    }


def _sanitize_provider_report(payload: object) -> dict[str, object]:
    """Keep only the provider health fields and stable codes safe for CLI output."""
    raw_status = payload.get("status") if isinstance(payload, dict) else None
    status = (
        raw_status
        if isinstance(raw_status, str) and raw_status in _PROVIDER_HEALTH_STATUSES
        else "unknown"
    )
    raw_providers = payload.get("providers") if isinstance(payload, dict) else None
    if not isinstance(raw_providers, list):
        return {"status": status, "providers": []}

    providers: list[dict[str, str]] = []
    for item in raw_providers:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        try:
            if not isinstance(name, str):
                continue
            validate_provider_name(name)
        except ValueError:
            continue

        raw_provider_status = item.get("status")
        provider_status = (
            raw_provider_status
            if isinstance(raw_provider_status, str)
            and raw_provider_status in _PROVIDER_HEALTH_STATUSES
            else "unknown"
        )
        safe_item = {"name": name, "status": provider_status}
        reason = item.get("reason")
        if isinstance(reason, str):
            safe_item["reason"] = (
                reason if reason in _PROVIDER_HEALTH_REASONS else "health_check_failed"
            )
        providers.append(safe_item)
    return {"status": status, "providers": providers}
