# ADR-0002: Tier Skills into Bounded Active Symlinks and Zero-Token Vault Archives

- **Status**: Accepted
- **Date**: 2026-12-20
- **Supersedes**: None

## Context

Accumulating hundreds of specialized agent skills degrades session performance when all skill frontmatter descriptors are injected simultaneously, consuming tens of thousands of tokens per turn and diluting tool selection accuracy. Conversely, removing native skill symlinks entirely breaks automatic intent discovery in modern coding agents.

## Decision Drivers

- Enforce a hard upper bound on resident skill metadata tokens (`<= 3,800` tokens by default).
- Preserve zero-friction native skill discovery for high-frequency workflows.
- Keep long-tail skills searchable and mountable on demand at zero baseline context cost.

## Alternatives Considered

### Option A: Mount all skills permanently across all clients
- **Pros**: Full automatic discovery with no manual mount step.
- **Cons**: Unbounded prompt bloat, degraded instruction adherence, and noisy skill collisions.

### Option B: Replace all native skill symlinks with plain Markdown link lists
- **Pros**: Near-zero resident token overhead.
- **Cons**: Eliminates automatic skill triggering; users must manually reference skills on every task.

### Option C: Dual-pool tiering (`skills-active/` hot symlinks + `skills-vault/` cold archive)
- **Pros**: Retains native discovery for core skills while compressing baseline context by >90%; cold skills remain one command (`ai-core skill mount`) away.
- **Cons**: Long-tail skills require an explicit mount step or discovery via `ai-core context` / `ai-core skill vault`.

## Decision

We adopt Option C, pairing a token-budgeted active skill pool symlinked across clients with an untracked cold archive vault.

## Consequences

### Positive
- Predictable, bounded resident token footprint independent of total skill library growth.
- Fast Git operations and clean CI verification on the core kernel repository.

### Trade-offs & Technical Debt
- Cold archive contents in `skills-vault/` are excluded from Git and backed up separately.

### Follow-up & Re-evaluation Triggers
- Surface matching cold-pool candidates automatically in `ai-core context`.
- Revisit dual-pool separation if major clients adopt native zero-token lazy skill indexing.
