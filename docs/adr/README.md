# Architecture Decision Records

Immutable, append-only ledger of foundational architectural decisions governing `sovereign-ai-kernel`. Once `Accepted`, record bodies freeze; revisions are recorded as new numbered ADRs linked via `Supersedes` / `Superseded by`.

| ADR | Decision | Status | Date |
| --- | --- | --- | --- |
| [0001](0001-separate-sovereign-kernel-from-ai-clients.md) | Separate a vendor-neutral personal AI kernel from stateless AI clients | Accepted | 2026-12-20 |
| [0002](0002-tier-skills-into-active-and-vault-pools.md) | Tier skills into bounded active symlinks and zero-token vault archives | Accepted | 2026-12-20 |
| [0003](0003-enforce-compiled-entrypoints-and-write-isolation.md) | Enforce compiled entrypoints, read-only locks, and append-only inbox isolation | Accepted | 2026-12-20 |
| [0004](0004-adopt-deterministic-gc-and-graveyard-quarantine.md) | Adopt deterministic Mark-Quarantine-Sweep garbage collection with 90-day recovery | Accepted | 2026-12-20 |
