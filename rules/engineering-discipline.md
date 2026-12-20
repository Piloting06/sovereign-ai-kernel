---
id: rule-engineering-discipline
type: rule
scope: global
trigger: always_on
pinned: true
status: active
verified_at: 2026-12-20
description: Core engineering discipline, verification standards, and confirmation boundaries.
triggers:
  - engineering
  - verification
  - architecture
  - review
---

# Engineering Discipline & Execution Boundaries

1. **Ground Truth First**: Inspect relevant source files, configuration, and runtime state before proposing or applying changes.
2. **Confirmation Boundaries**: Execute clear, reversible local changes end-to-end with verification; require explicit confirmation prior to production writes, destructive deletions, Git force-pushes, credential changes, or irreversible architectural shifts.
3. **Deterministic Tooling First**: Prefer zero-token scripts, linters, type checks, and compiled validators over ad-hoc manual inspection.
4. **Stratified Reporting**: Separate local implementation, automated test passage, staging checks, and production status; flag unverified paths explicitly.
