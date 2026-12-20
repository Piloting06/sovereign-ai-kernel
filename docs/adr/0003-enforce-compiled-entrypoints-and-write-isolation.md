# ADR-0003: Enforce Compiled Entrypoints, Read-Only Locks, and Append-Only Inbox Isolation

- **Status**: Accepted
- **Date**: 2026-12-20
- **Supersedes**: None

## Context

When multiple autonomous agents operate against a shared global configuration tree, prose instructions alone fail to prevent entrypoint bloat, stray files at the repository root, silent edits to frozen ADRs, and concurrent overwrite races on shared memory indexes.

## Decision Drivers

- Prevent unintended direct mutations to constitutional boundaries, canonical rules, frozen ADRs, and compiled entrypoints.
- Allow concurrent multi-agent sessions to submit proposals and notes safely without write races.
- Guarantee deterministic mechanical enforcement with zero LLM token cost.

## Alternatives Considered

### Option A: Writable directory governed by prompt guidelines
- **Pros**: Minimal friction for ad-hoc edits.
- **Cons**: Inevitable configuration rot, silent rule drift, and unreviewable agent side effects.

### Option B: Compiled entrypoints + Red/Yellow/Green write isolation + 7-rule `ai-core gate`
- **Pros**: Protected paths default to POSIX read-only (`ai-core lock`); `AGENTS.md` and client adapters are deterministic build outputs; all agent proposals land as atomic timestamped files in `inbox/`; merges require passing `ai-core gate` and Git verification.
- **Cons**: Kernel updates require an explicit `unlock -> build -> gate -> lock` loop.

## Decision

We adopt Option B to establish a mechanical anti-corruption boundary between autonomous agents and the canonical kernel.

## Consequences

### Positive
- Eliminates concurrent write clobbering and enables instant rollback (`ai-core reset`) to the last verified Git commit.
- Auto-generates a self-contained `dist/portable-context.md` bundle for web and mobile clients lacking local filesystem access.

### Trade-offs & Technical Debt
- Same-user POSIX read-only locks stop accidental tool edits but cannot block an explicitly adversarial shell running `chmod`; Git status auditing and CI gates serve as the second line of defense.

### Follow-up & Re-evaluation Triggers
- Run `ai-core gate` and unit tests in GitHub Actions on every push and pull request.
- Consider container read-only bind mounts (`:ro`) when deploying unattended remote agent runners.
