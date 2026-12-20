#!/usr/bin/env python3
"""Automated regression tests for Sovereign AI Kernel."""

from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import ai_core  # noqa: E402


def make_sandbox(tmp: Path) -> Path:
    kroot = tmp / "kernel"
    for sub in ("rules", "docs/adr", "memory", "inbox", "scripts", "hooks", "skills-active/pinned-skill", "skills-active/stale-skill", "skills-vault/cold-rust"):
        (kroot / sub).mkdir(parents=True)

    cfg = {
        "version": "2.0.0",
        "anchors": {"AI_CORE": str(kroot), "AI_MEMORY": str(tmp / "mem")},
        "budgets": {"agents_md_max_lines": 80, "single_rule_max_lines": 120, "resident_tokens_max": 3800, "stale_verification_days": 120},
        "whitelist_root_entries": [".git", "AGENTS.md", "CONSTITUTION.md", "kernel.json", "docs", "hooks", "inbox", "memory", "rules", "scripts", "skills-active", "skills-vault", "state", "dist", "_graveyard"],
        "protected_paths": ["CONSTITUTION.md", "AGENTS.md", "kernel.json", "rules", "docs/adr"],
        "pinned_skills": ["pinned-skill"],
        "gc": {"inactive_skill_days": 60, "telemetry_warmup_days": 60, "graveyard_retention_days": 90, "merged_inbox_retention_days": 7, "client_cache_alert_gb": 15.0, "client_cache_targets": []},
        "clients": {},
    }
    (kroot / "kernel.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    (kroot / "CONSTITUTION.md").write_text("---\nid: constitution\ntype: constitution\nscope: global\npinned: true\nstatus: active\nverified_at: 2026-12-20\n---\n# Constitution\n", encoding="utf-8")
    (kroot / "rules" / "base.md").write_text("---\nid: rule-base\ntype: rule\nscope: global\ntrigger: always_on\npinned: true\nstatus: active\nverified_at: 2026-12-20\ndescription: Base rules\ntriggers:\n  - core\n---\n# Base Rule\n", encoding="utf-8")
    (kroot / "memory" / "REGISTRY.md").write_text("# Registry\n", encoding="utf-8")
    (kroot / "inbox" / "README.md").write_text("# Inbox\n", encoding="utf-8")
    (kroot / "scripts" / "projects.json").write_text(json.dumps({"workbenches": {}, "sites": [], "deadlines": []}), encoding="utf-8")
    (kroot / "skills-active" / "pinned-skill" / "SKILL.md").write_text("---\nname: pinned-skill\ndescription: Core review helper\n---\nBody\n", encoding="utf-8")
    (kroot / "skills-active" / "stale-skill" / "SKILL.md").write_text("---\nname: stale-skill\ndescription: Temporary helper\n---\nBody\n", encoding="utf-8")
    (kroot / "skills-vault" / "cold-rust" / "SKILL.md").write_text("---\nname: cold-rust\ndescription: Rust async debugging\n---\nBody\n", encoding="utf-8")
    (kroot / "docs" / "adr" / "0001-init-kernel.md").write_text(
        "# ADR-0001: Init kernel\n\n- **Status**: Accepted\n- **Date**: 2026-12-20\n\n"
        "## Context\nNeed SSOT.\n\n## Decision Drivers\n- Fast\n\n"
        "## Alternatives Considered\n\n### Option A\nOld\n\n### Option B\nNew\n\n"
        "## Decision\nChoose B.\n\n## Consequences\n\n### Positive\n- Good\n",
        encoding="utf-8",
    )
    subprocess.run(["git", "-C", str(kroot), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(kroot), "config", "user.email", "ci@local"], check=True)
    subprocess.run(["git", "-C", str(kroot), "config", "user.name", "CI"], check=True)
    ai_core.Kernel(kroot).build(sync_clients=False)
    subprocess.run(["git", "-C", str(kroot), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(kroot), "commit", "-q", "-m", "init"], check=True)
    return kroot


class SovereignKernelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="sovereign_kernel_test_"))
        self.kroot = make_sandbox(self.tmp)
        self.k = ai_core.Kernel(self.kroot)

    def tearDown(self) -> None:
        self.k.unlock()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_build_and_gate_pass(self) -> None:
        rc, errors, _ = self.k.gate()
        self.assertEqual(rc, 0, f"Unexpected errors: {errors}")
        self.assertTrue((self.kroot / "dist" / "portable-context.md").is_file())

    def test_gate_blocks_wild_root_file(self) -> None:
        (self.kroot / "AGENT_SCRATCH.md").write_text("junk", encoding="utf-8")
        rc, errors, _ = self.k.gate()
        self.assertEqual(rc, 1)
        self.assertTrue(any("G1 Whitelist" in e for e in errors))

    def test_gate_blocks_frozen_adr_mutation(self) -> None:
        adr = self.kroot / "docs" / "adr" / "0001-init-kernel.md"
        adr.write_text(adr.read_text(encoding="utf-8") + "\nMutated\n", encoding="utf-8")
        rc, errors, _ = self.k.gate(base_ref="HEAD")
        self.assertEqual(rc, 1)
        self.assertTrue(any("G4 ADR Freeze" in e for e in errors))

    def test_gate_blocks_hardcoded_home_path(self) -> None:
        bad = self.kroot / "rules" / "bad.md"
        bad.write_text("---\nid: bad\ntype: rule\nscope: global\nstatus: active\nverified_at: 2026-12-20\n---\n/Users/alice/private\n", encoding="utf-8")
        rc, errors, _ = self.k.gate()
        self.assertEqual(rc, 1)
        self.assertTrue(any("G6 Hygiene" in e for e in errors))

    def test_lock_unlock_and_rebuild(self) -> None:
        self.k.lock()
        self.assertTrue(self.k.is_locked())
        self.assertEqual(stat.S_IMODE((self.kroot / "CONSTITUTION.md").stat().st_mode) & 0o222, 0)
        self.assertEqual(self.k.build(sync_clients=False), 0)
        self.k.unlock()
        self.assertFalse(self.k.is_locked())

    def test_inbox_atomic_submissions(self) -> None:
        p1 = self.k.inbox_add("codex", "idea", "Body A")
        p2 = self.k.inbox_add("codex", "idea", "Body B")
        self.assertNotEqual(p1, p2)
        self.assertEqual(len(self.k.inbox_list()), 2)

    def test_gc_quarantine_and_restore(self) -> None:
        mem_dir = self.tmp / "mem"
        mem_dir.mkdir(parents=True)
        expired = mem_dir / "temp.md"
        pinned = mem_dir / "keep.md"
        expired.write_text("---\nid: temp\nexpires_at: 2020-01-01\n---\nOld\n", encoding="utf-8")
        pinned.write_text("---\nid: keep\npinned: true\nexpires_at: 2020-01-01\n---\nPinned\n", encoding="utf-8")
        rep = self.k.gc(dry_run=False, sync_clients=False, memory_root_override=mem_dir)
        self.assertFalse(expired.exists())
        self.assertTrue(pinned.exists())
        self.assertIsNotNone(rep["snapshot_tag"])
        self.assertEqual(self.k.restore("temp"), 0)
        self.assertTrue(expired.exists())

    def test_gc_demotes_only_unpinned_inactive_skill(self) -> None:
        old_date = (dt.date.today() - dt.timedelta(days=90)).isoformat()
        self.k.save_usage({"initialized_at": old_date, "skills": {}})
        rep = self.k.gc(dry_run=False, sync_clients=False)
        demoted = [d["name"] for d in rep["demoted_skills"]]
        self.assertIn("stale-skill", demoted)
        self.assertNotIn("pinned-skill", demoted)

    def test_gc_cache_protects_memory_and_auth(self) -> None:
        proj = self.tmp / "claude_proj" / "demo"
        (proj / "memory").mkdir(parents=True)
        old_log = proj / "old.jsonl"
        mem = proj / "memory" / "keep.jsonl"
        old_log.write_text("x" * 2048, encoding="utf-8")
        mem.write_text("keep", encoding="utf-8")
        baks = self.tmp / "baks"
        baks.mkdir()
        auth_bak = baks / "auth.json.bak"
        old_bak = baks / "old.sqlite"
        auth_bak.write_text("keep", encoding="utf-8")
        old_bak.write_text("y" * 4096, encoding="utf-8")
        old_ts = (dt.datetime.now() - dt.timedelta(days=120)).timestamp()
        for fp in (old_log, mem, auth_bak, old_bak):
            os.utime(fp, (old_ts, old_ts))
        self.k.cfg["gc"]["client_cache_targets"] = [
            {"id": "claude", "path": str(self.tmp / "claude_proj"), "mode": "recursive_files", "glob": "*.jsonl", "exclude_dirs": ["memory"], "retention_days": 30},
            {"id": "baks", "path": str(baks), "exclude_prefixes": ["auth"], "retention_days": 30},
        ]
        self.k.gc(dry_run=False, include_caches=True, execute_caches=True, sync_clients=False)
        self.assertFalse(old_log.exists())
        self.assertTrue(mem.exists())
        self.assertFalse(old_bak.exists())
        self.assertTrue(auth_bak.exists())

    def test_context_and_mcp_protocol(self) -> None:
        ctx = self.k.assemble_context(task="rust async architecture")
        self.assertTrue(any(s["name"] == "cold-rust" for s in ctx["vault_skills_candidates"]))
        self.assertGreaterEqual(len(ctx["adrs"]), 1)
        init_r = self.k.handle_mcp_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_r["result"]["serverInfo"]["name"], "sovereign-ai-kernel")
        call_r = self.k.handle_mcp_request({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "ai_core_search_vault", "arguments": {"query": "rust"}}})
        self.assertIn("cold-rust", call_r["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
