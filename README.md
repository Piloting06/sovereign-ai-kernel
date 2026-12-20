# Sovereign AI Kernel

English | [简体中文](README.zh-CN.md)

**A vendor-neutral, zero-dependency control plane for multi-client AI engineering.**  
<sub>一套零第三方依赖、跨客户端编译的个人主权 AI 内核：将规则、记忆路由、分层技能、不可变 ADR 与确定性脚本收口于单一真源。</sub>

[![CI](https://github.com/Piloting06/sovereign-ai-kernel/actions/workflows/ci.yml/badge.svg)](https://github.com/Piloting06/sovereign-ai-kernel/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B%20stdlib%20only-0f172a?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-0f172a?style=flat-square)

Modern AI coding workflows routinely span multiple clients—Antigravity, Claude Code, Codex, Cursor, ZCode, and web/mobile chats. Without a durable architectural boundary, rules drift across clients, skills bloat every prompt window, concurrent agents overwrite shared state, and historical rationale decays.

`sovereign-ai-kernel` solves this by inverting ownership: **your rules, memory pointers, tiered skills, immutable ADRs, and deterministic scripts live in one local-first Git kernel (`~/.ai-core`), while every AI client is reduced to a replaceable compute peripheral.**

<p align="center">
  <img src="assets/architecture.svg" width="100%" alt="Sovereign AI Kernel Five-Layer Architecture" />
</p>

---

## Architectural Invariants

1. **Single-Source Compilation (`build`)** — Canonical Markdown rules with YAML frontmatter compile into a bounded entrypoint (`AGENTS.md`), machine-readable IR (`dist/manifest.json`), client-native thin adapters (`CLAUDE.md`, `AGENTS.md`, `.mdc`, rule symlinks), and a self-contained `dist/portable-context.md` bundle for web and mobile clients lacking local filesystem access.
2. **Three-Zone Write Isolation (`lock` / `inbox` / `gate`)** — Core paths (`CONSTITUTION.md`, `AGENTS.md`, `rules/`, accepted `docs/adr/`, `scripts/`) stay read-only locked by default. Autonomous agents submit proposals atomically into an append-only `inbox/`, preventing concurrent clobbering and unauthorized mutations.
3. **Immutable ADR Ledger (`docs/adr/`)** — Architectural decisions are strictly separated from live operational routing maps. `ai-core gate` verifies against Git history that accepted ADR bodies have never been altered; superseding a decision requires a new numbered record.
4. **Tiered Skill Pools & `O(1)` Context Assembly (`context`)** — High-frequency skills stay natively symlinked within a hard token ceiling, while long-tail skills reside in a zero-token `skills-vault/`. A deterministic assembler resolves matching rules, project docs, active skills, vault candidates, and relevant ADRs in milliseconds with zero LLM calls.
5. **Deterministic Garbage Collection (`gc` / `restore`)** — Mark-Quarantine-Sweep lifecycle transitions `expires_at`-expired notes into `_graveyard/` (90-day one-command recovery), demotes unpinned inactive skills back to `skills-vault/`, repairs dangling symlinks, and audits external client caches without touching protected `memory/` or `auth*` files.

---

## Write Isolation Matrix

| Zone | Paths | Enforcement | Recovery |
| --- | --- | --- | --- |
| **Red Zone (Protected Core)** | `CONSTITUTION.md`, `AGENTS.md`, `kernel.json`, `rules/`, `docs/adr/`, `scripts/`, `hooks/` | POSIX read-only (`ai-core lock`, optional macOS `chflags uchg`) | `ai-core gate` + 1-second `ai-core reset` to Git `HEAD` |
| **Yellow Zone (Append-Only)** | `inbox/` (untracked except `README.md`) | Timestamped atomic files via `ai-core inbox add` | Auto-swept by `ai-core gc` after merge retention window |
| **Green Zone (Peripherals)** | `~/.claude`, `~/.codex`, `~/.gemini`, `~/.cursor`, `~/.zcode` | One-way compiled outputs & symlinks only | Safe opt-in cache pruning (`--caches --execute-caches`) |

---

## Quickstart

```sh
git clone https://github.com/Piloting06/sovereign-ai-kernel.git ~/.ai-core
bash ~/.ai-core/bootstrap.sh
ai-core doctor
```

### Control Plane Commands

```sh
# Compile & verify
ai-core build                                    # Compile AGENTS.md, manifest, portable bundle & sync clients
ai-core gate [--base origin/main]                # 7-rule zero-token anti-corruption & ADR-freeze check
ai-core doctor                                   # Lock state, Git hygiene, budgets & drift inspection

# O(1) context assembly & tiered skills
ai-core context --cwd "$PWD" --task "refactor"   # Deterministic minimal context pack (~70ms, 0 tokens)
ai-core skill vault rust                         # Search zero-token cold archive
ai-core skill mount <name> / unmount <name>      # Move between active symlinks and cold vault

# Multi-agent isolation & lifecycle
ai-core inbox add --client codex --topic "lint" --body "..." --expires 2027-01-31
ai-core unlock && ai-core build && ai-core gate && ai-core lock
ai-core gc --dry-run                             # Preview expired TTL docs, dead links & cache footprint
ai-core restore <query>                          # Restore quarantined items from _graveyard/

# Optional protocol adapter
ai-core mcp                                      # Zero-dependency stdio JSON-RPC 2.0 MCP server
```

> **Protocol Independence**: MCP (`ai-core mcp`) is only one optional surface on top of the kernel—useful for clients without shell execution. Native adapters, CLI commands, and `dist/portable-context.md` operate independently of MCP.

---

## Design Decisions

Foundational trade-offs are documented as immutable records under [`docs/adr/`](docs/adr/README.md):

- [ADR-0001](docs/adr/0001-separate-sovereign-kernel-from-ai-clients.md) — Separate a vendor-neutral personal AI kernel from stateless AI clients
- [ADR-0002](docs/adr/0002-tier-skills-into-active-and-vault-pools.md) — Tier skills into bounded active symlinks and zero-token vault archives
- [ADR-0003](docs/adr/0003-enforce-compiled-entrypoints-and-write-isolation.md) — Enforce compiled entrypoints, read-only locks, and append-only inbox isolation
- [ADR-0004](docs/adr/0004-adopt-deterministic-gc-and-graveyard-lifecycle.md) — Adopt deterministic Mark-Quarantine-Sweep garbage collection with 90-day recovery

## License

[MIT](LICENSE)
