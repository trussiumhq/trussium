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

## Examples of superseded branches

`trussium-provider-vllm/feat/vllm-provider` is not a merge candidate: its
diff against current `main` removes current CI, release, and lock files, while
the vLLM adapter is already present on `main` and its test suite passes. This
branch should remain archived until its remote branch is retired.

The same review rule applies to old dependency-only branches whose changes are
already represented by the current release lockfile. A branch is not merged
just because its commit is absent from the ancestry; content and validation
are authoritative.

The local provider branches reviewed in this pass were removed after review:
Anthropic dependency/multimodal branches, vLLM adapter/dependency/formatting
branches, LibreTranslate adapter/dependency branches, and Piper dependency
branches. Their remote branches were left untouched; branches with regressions
or obsolete lockfile changes were not merged into production.

Harness branches such as `feat/125-collapsible-task-progress`,
`feat/127-responsive-settings-cloud-views`, `feat/129-capability-routing`,
and `feat/tauri-desktop` are large historical snapshots with substantial
bundle, lockfile, and UI divergence from current `main`. They are not safe
fast-forward or cherry-pick candidates. Their remote branches remain available
for targeted extraction if a specific capability is still required; the live
harness and current test suite are the source of truth for behavior.

Cloud branches show the same pattern: most are older portal/control-plane
snapshots with large deletions relative to current `main`, so they are not
safe merge candidates without extracting one feature at a time. The local
`trussium-cloud/fix/firebase-oauth-redirect-domain` branch was identical to
current `main` and was removed locally; its remote branch was not changed.

The Python SDK `feat/single-attempt-completion` branch passes 18 tests, but it
depends on a `/v1/chat/completions/single-attempt` runtime endpoint that current
`trussium/main` does not expose. It is therefore retained as a coordinated
SDK/runtime change rather than merged as an incomplete client-only feature.

The remaining smaller repositories were checked as well. `trussium-go` main
passes `go test ./...` (the first sandbox run was blocked by local listener
permissions, then passed with the normal test permission). Helm main passes
`helm lint charts/*`. `trussium-operator` has no remaining local feature
branch and its main branch is synchronized. The old Go and Helm branches are
remote-gone, deletion-heavy snapshots and are retained locally because Git
does not consider them merged; they are not production merge candidates.

The Knowledge Agent branches are also remote-gone historical snapshots. Its
unit/integration checks cannot currently be run from the checked-out
environment because the repository's optional dependencies (`jwt` and the
local `trussium_sdk` package) are not installed; this is an environment/setup
gap, not evidence that a branch should be merged. They remain preserved for
targeted recovery. Documentation branches in `trussiumhq.github.io` are
similarly preserved when they contain unique, remote-gone content rather than
force-deleted, since they may contain publishable material that needs a
content review.
