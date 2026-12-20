# ADR-0001: Separate a Vendor-Neutral Personal AI Kernel from Stateless AI Clients

- **Status**: Accepted
- **Date**: 2026-12-20
- **Supersedes**: None

## Context

Developers increasingly operate multiple AI coding clients concurrently (Antigravity, Claude Code, Codex, Cursor, ZCode, and web/mobile chats). Maintaining independent instruction files, skill directories, and ad-hoc memory notes in each client causes rule drift, vendor lock-in, and high migration overhead whenever tooling changes.

## Decision Drivers

- Any new AI client should inherit complete rules, memory pointers, and tooling by reading a single canonical entrypoint or portable bundle.
- Client installations and caches must remain disposable without risking loss of accumulated engineering workflows or architectural history.
- Configuration must remain free of hardcoded machine paths to support reproducible multi-machine bootstrap.

## Alternatives Considered

### Option A: Maintain independent client-native configs
- **Pros**: Zero build tooling; direct access to client-specific conventions.
- **Cons**: Guaranteed multi-client drift and repeated onboarding cost across tool switches.

### Option B: Store live rules and skill maps directly inside ADR files
- **Pros**: Single directory for both history and active configuration.
- **Cons**: Violates ADR immutability—ADRs record frozen historical rationale ("why"), whereas operational routing maps mutate continuously ("what now").

### Option C: Five-layer orthogonal kernel (`~/.ai-core`) with ADRs scoped to L0 history
- **Pros**: Decouples slow-changing constitutional/ADR history from dynamic routing maps, tiered skills, and client adapters; one source compiles to every client format.
- **Cons**: Introduces a lightweight, stdlib-only compiler and CLI layer (`scripts/ai_core.py`).

## Decision

We adopt Option C, establishing `~/.ai-core` as a vendor-neutral personal AI kernel and treating all AI clients as replaceable compute peripherals.

## Consequences

### Positive
- Switching or resetting any AI client requires zero manual re-onboarding.
- Personal engineering assets live in a single auditable Git repository with reproducible bootstrap.

### Trade-offs & Technical Debt
- Supporting future clients with novel configuration schemas requires adding a small adapter renderer in `scripts/ai_core.py`.

### Follow-up & Re-evaluation Triggers
- Maintain zero third-party runtime dependencies so `bootstrap.sh` runs cleanly on macOS and Linux.
- Re-evaluate adapter complexity if the industry converges on a single universal client configuration standard.
