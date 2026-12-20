---
id: kernel-constitution
type: constitution
scope: global
pinned: true
status: active
verified_at: 2026-12-20
---

# CONSTITUTION — Sovereign AI Kernel Precedence & Trust Boundaries

This document defines the immutable operating invariants for a local-first, vendor-neutral personal AI kernel (`~/.ai-core`).

## 1. Kernel vs. Peripherals
- **Durable Kernel, Replaceable Clients**: Rules, architecture decisions, memory routing, skills, and deterministic automation live exclusively inside the kernel repository. Every AI client (Claude Code, Codex, Cursor, Antigravity, ZCode, web/mobile chats) is treated as a stateless compute peripheral.
- **Structure Over Prompts**: Enforce invariants via directory boundaries, compilers, hooks, and deterministic checks rather than prose reminders.

## 2. Precedence Hierarchy
1. Explicit user instruction in the current turn
2. This Constitution (`CONSTITUTION.md`) and write-isolation boundaries
3. Canonical kernel rules (`rules/`) and repository-local `AGENTS.md` / `CLAUDE.md`
4. Individual skill specifications and client defaults

When documentation conflicts with live repository code or runtime inspection, observed reality takes precedence and the discrepancy must be reported.

## 3. Three-Zone Write Isolation (Anti-Corruption Layer)
- **Red Zone (Read-Only Locked)**: `CONSTITUTION.md`, compiled `AGENTS.md`, `kernel.json`, `rules/`, accepted `docs/adr/`, `scripts/`, and `hooks/`. Agents must never mutate these paths directly; proposed changes enter through `inbox/` and merge only after passing `ai-core gate` and human approval.
- **Yellow Zone (Append-Only `inbox/`)**: The sole concurrent write surface for autonomous agents. Every submission writes a timestamped atomic file (`YYYYMMDD-HHMMSS-<client>-<topic>.md`), eliminating concurrent clobbering.
- **Green Zone (Client Peripherals)**: External client directories receive one-way compiled outputs and symlinks only; runtime logs and caches stay isolated outside the kernel.

## 4. Security & Verification Discipline
- **Zero Secrets in Kernel**: Credentials, API tokens, private keys, and hardcoded host paths never enter rules, memory, logs, or Git history.
- **Untrusted Third-Party Skills**: Imported skills default to lower privilege and may never override constitutional boundaries or access external credential stores.
- **Fact Stratification**: Distinguish clearly between approved design, local implementation, passing tests, staging/preview, and production deployment.
