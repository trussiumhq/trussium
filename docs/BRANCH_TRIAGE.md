# Branch triage and synchronization policy

This repository family uses `main` as the production baseline. Feature branches
are not merged merely because they exist; they must add behavior that is still
needed, pass the owning repository's checks, and have a clear integration point.

## Current disposition

- `main` branches are synchronized with their tracked remotes.
- Fully merged local branches have been removed.
- Active remote feature branches are preserved for review.
- Local-only branches are preserved when their remote was deleted and their
  commits are not in `main`; they may contain recoverable work.
- Generated caches and build artifacts are not treated as branch work.

## Review workflow

For each remaining branch:

1. Compare its merge base and file-level diff with `main`.
2. Check whether the remote branch is still active.
3. Run the repository's unit, integration, and build checks.
4. Exercise changed behavior in the live harness or service when applicable.
5. Merge only validated, still-needed changes; otherwise archive or delete the
   branch after confirming no unique commits are required.

## Evidence from the latest validation pass

- Core runtime: 693 passed, 2 skipped.
- Agent harness: 5 passed.
- Gemini provider: 6 passed.
- vLLM provider: 4 passed.
- Cloud API: passed.
- Live harness session routing and reload persistence: passed.

The runtime tests explicitly isolate the developer `.env` provider selection so
local Gemini credentials cannot change deterministic test defaults.
