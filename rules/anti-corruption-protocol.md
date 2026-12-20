---
id: rule-anti-corruption-protocol
type: rule
scope: global
trigger: model_decision
pinned: true
status: active
verified_at: 2026-12-20
description: Multi-agent write isolation, inbox proposal workflow, and lifecycle GC rules when modifying the kernel.
triggers:
  - ai-core
  - kernel
  - inbox
  - adr
  - gc
---

# Multi-Agent Write Isolation & Lifecycle Protocol

1. **Read-Only Protected Core**: `CONSTITUTION.md`, compiled `AGENTS.md`, `kernel.json`, `rules/`, accepted `docs/adr/`, and `scripts/` remain read-only locked during routine sessions. Never edit compiled `AGENTS.md` directly or create unregistered files at the repository root.
2. **Append-Only Proposal Surface**: Submit rule proposals, draft ADRs, or concurrent session notes via `ai-core inbox add --client <name> --topic <slug> --body "<text>"`.
3. **Authorized Maintenance Loop**: Kernel changes follow `ai-core unlock` → edit source → `ai-core build` → `ai-core gate` → `ai-core lock`. Superseding an accepted ADR requires a new numbered record rather than mutating frozen history.
4. **Bounded Lifecycles**: Tag transient notes with `expires_at: YYYY-MM-DD`; expired documents and unpinned inactive skills transition cleanly into `_graveyard/` (90-day recovery window via `ai-core restore`) or `skills-vault/`.
