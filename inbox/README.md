# inbox/ — Concurrent Append-Only Proposal Surface (Yellow Zone)

All autonomous clients submit rule proposals, draft ADRs, or ephemeral notes here as independent timestamped files:

```sh
ai-core inbox add --client claude --kind proposal --topic "strict-lint" --body "Enforce zero-warning builds"
ai-core inbox add --client codex --kind memory --topic "migration-window" --expires 2027-01-31 --body "Temporary context"
```

Files created here are excluded from Git tracking (except this `README.md`), preventing unreviewed agent artifacts from polluting the canonical repository.
