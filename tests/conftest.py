"""Shared pytest configuration for Trussium tests."""

import os

# Keep a developer's local .env (for example, a Gemini key) from changing the
# provider-neutral defaults expected by the deterministic test suite. Individual
# tests and integration fixtures still override these values explicitly.
os.environ.setdefault("TRUSSIUM_PROVIDER__NAME", "openai")
