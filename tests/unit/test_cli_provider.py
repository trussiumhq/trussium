from __future__ import annotations

import json
import sys

import pytest

from trussium.cli import main


def test_cli_provider_list(capsys: pytest.CaptureFixture[str]) -> None:
    main(["provider", "list"])
    out = capsys.readouterr().out.strip()
    payload = json.loads(out)
    assert "providers" in payload
    assert isinstance(payload["providers"], list)


def test_cli_provider_install_and_uninstall(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[list[str]] = []

    def fake_run(cmd: list[str], check: bool = False) -> None:
        assert check is True
        calls.append(cmd)

    monkeypatch.setattr("subprocess.run", fake_run)
    main(["provider", "install", "anthropic"])
    main(["provider", "uninstall", "trussium-provider-gemini"])

    assert calls == [
        [sys.executable, "-m", "pip", "install", "trussium-provider-anthropic"],
        [sys.executable, "-m", "pip", "uninstall", "-y", "trussium-provider-gemini"],
    ]
