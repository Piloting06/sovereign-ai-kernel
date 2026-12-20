# ADR-0004: Adopt Deterministic Mark-Quarantine-Sweep Garbage Collection with 90-Day Recovery

- **Status**: Accepted
- **Date**: 2026-12-20
- **Supersedes**: None

## Context

Long-lived personal AI workspaces accumulate entropy: transient campaign notes stay in active context after expiration, unused hot skills consume resident tokens indefinitely, broken client symlinks linger, and external client session logs grow to tens of gigabytes.

## Decision Drivers

- Automate pruning of expired context, dead symlinks, and stale caches using deterministic rules rather than LLM guesswork.
- Prevent irreversible accidental deletion of high-value rules, memories, or active client state.
- Support explicit time-to-live (`expires_at`) metadata for inherently temporary notes.

## Alternatives Considered

### Option A: Manual periodic cleanup
- **Pros**: Complete human discretion on every deletion.
- **Cons**: High maintenance friction leads to months of deferred cleanup and gradual context degradation.

### Option B: Immediate hard deletion upon rule match
- **Pros**: Simplest implementation and immediate reclamation.
- **Cons**: Unacceptable blast radius if a threshold misclassifies a still-needed asset.

### Option C: Mark-Quarantine-Sweep (`ai-core gc`) with `_graveyard/`, `pinned: true` immunity, and Git pre-GC tags
- **Pros**: Expired documents exit active context immediately (0 token cost) while remaining 1-command restorable (`ai-core restore`) for 90 days; pinned assets are immune; external cache pruning requires explicit opt-in and excludes protected directories such as `memory/` and `auth*`.
- **Cons**: Requires maintaining lightweight graveyard metadata and skill usage telemetry.

## Decision

We adopt Option C as the lifecycle engine for `sovereign-ai-kernel`.

## Consequences

### Positive
- Continuous context hygiene with a reversible 90-day safety net and automatic Git snapshot tags.
- Safe reclamation of gigabytes of stale external client logs without disturbing active sessions or memories.

### Trade-offs & Technical Debt
- Inactive skill demotion enforces a telemetry warmup window (default 60 days) before automatically moving unpinned skills to `skills-vault/`.

### Follow-up & Re-evaluation Triggers
- Tune retention windows centrally via `kernel.json -> gc`.
- Add optional client hook telemetry if automatic per-invocation skill tracking becomes desirable.
