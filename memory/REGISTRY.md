---
id: memory-registry
type: registry
scope: global
pinned: true
status: active
verified_at: 2026-12-20
---

# Memory Registry

Central pointer index unifying durable user memory and ephemeral TTL-scoped context without creating conflicting parallel copies.

- **Primary Memory Store**: Configured via `anchors.AI_MEMORY` in `kernel.json`.
- **TTL Convention**: Transient operational notes declare `expires_at: YYYY-MM-DD` in YAML frontmatter so `ai-core gc` transitions them out of active context automatically upon expiry.
- **Concurrent Submissions**: Multi-agent sessions write atomic proposals to `inbox/` rather than competing over shared index files.
