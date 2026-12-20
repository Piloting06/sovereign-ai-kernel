# Sovereign AI Kernel · 个人主权 AI 内核

[English](README.md) | 简体中文

**一套零第三方依赖、与厂商解耦的多客户端 AI 工程控制面。**

[![CI](https://github.com/Piloting06/sovereign-ai-kernel/actions/workflows/ci.yml/badge.svg)](https://github.com/Piloting06/sovereign-ai-kernel/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B%20stdlib%20only-0f172a?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-0f172a?style=flat-square)

现代 AI 工程实践往往同时横跨多个客户端——Antigravity、Claude Code、Codex、Cursor、ZCode，以及网页与移动端对话。若缺乏清晰的架构边界，规则会在多端迅速漂移，数百个技能会持续吞噬提示词窗口，多 Agent 并发会互相覆盖共享状态，历史决策脉络也会随之腐烂。

`sovereign-ai-kernel` 通过反转所有权结构解决这一问题：**规则、记忆路由、分层技能、不可变 ADR 账本与确定性脚本统一收口于单一本地 Git 内核（`~/.ai-core`），所有 AI 客户端均降维为随时可替换的无状态算力外设。**

<p align="center">
  <img src="assets/architecture.svg" width="100%" alt="Sovereign AI Kernel 五层正交架构" />
</p>

---

## 核心架构不变量

1. **单一真源编译（`build`）** — 规范 Markdown 规则自带 YAML Frontmatter 元数据，由零依赖编译器自动生成有界总入口 `AGENTS.md`、机器可读索引 `dist/manifest.json`、各客户端原生薄壳适配器（`CLAUDE.md`、`AGENTS.md`、`.mdc`、规则软链），以及适用于网页/移动端的单文件便携包 `dist/portable-context.md`。
2. **三区写权限隔离（`lock` / `inbox` / `gate`）** — 核心路径（`CONSTITUTION.md`、`AGENTS.md`、`rules/`、已定案 `docs/adr/`、`scripts/`）默认只读锁定。多 Agent 仅允许向追加式气闸 `inbox/` 投递独立时间戳提案，物理杜绝并发写覆盖与未授权篡改。
3. **不可变 ADR 历史账本（`docs/adr/`）** — 将「当年为何如此决策」的冻结账本与「当前生效路由地图」严格解耦。`ai-core gate` 对比 Git 基线机械校验已 `Accepted` 的 ADR 正文是否被改写；推翻旧方案只能追加新编号记录并双向链接。
4. **热冷分层技能池与 `O(1)` 上下文装配（`context`）** — 高频核心技能在硬 Token 上限内原生软链，保留自动触发体验；长尾技能归档于零常驻成本的 `skills-vault/`。确定性装配引擎在毫秒级、零 LLM 消耗下精准解析当前目录与任务所需的规则、热技能、冷库候选与关联 ADR。
5. **确定性垃圾回收（`gc` / `restore`）** — 采用「标记 → 隔离冷墓园 → 过期清理（Mark-Quarantine-Sweep）」生命周期：带 `expires_at` 的临时记忆到期自动迁入 `_graveyard/`（立即退出上下文、保留 90 天一键复活期），长期未用且未打 `pinned: true` 的热技能自动降冷回 `skills-vault/`，外设缓存清理需显式授权且硬跳过 `memory/` 与 `auth*` 保护项。

---

## 三区写隔离矩阵

| 区域 | 覆盖路径 | 强制机制 | 恢复与自愈 |
| --- | --- | --- | --- |
| **红区（只读内核）** | `CONSTITUTION.md`, `AGENTS.md`, `kernel.json`, `rules/`, `docs/adr/`, `scripts/`, `hooks/` | POSIX 只读锁（`ai-core lock`，macOS 可选 `chflags uchg`） | `ai-core gate` 门禁 + `ai-core reset` 1 秒回归 Git `HEAD` |
| **黄区（追加气闸）** | `inbox/`（除 `README.md` 外均不入库） | 通过 `ai-core inbox add` 落独立时间戳原子文件，零并发冲突 | 合并超保留期后由 `ai-core gc` 自动清扫 |
| **绿区（外设客户端）** | `~/.claude`, `~/.codex`, `~/.gemini`, `~/.cursor`, `~/.zcode` | 仅接收内核单向编译产物与只读软链 | 显式 `--caches --execute-caches` 按白名单安全瘦身 |

---

## 快速上手

```sh
git clone https://github.com/Piloting06/sovereign-ai-kernel.git ~/.ai-core
bash ~/.ai-core/bootstrap.sh
ai-core doctor
```

### 控制面常用命令

```sh
# 编译与门禁
ai-core build                                    # 编译 AGENTS.md、manifest、便携包并同步各端
ai-core gate [--base origin/main]                # 7 项零 Token 防污染、预算与 ADR 冻结硬校验
ai-core doctor                                   # 巡检只读锁态、Git 洁净度、预算与多端漂移

# O(1) 上下文装配与分层技能
ai-core context --cwd "$PWD" --task "refactor"   # ~70ms 确定性装配最小上下文包（0 Token）
ai-core skill vault rust                         # 检索零常驻成本的冷库技能
ai-core skill mount <name> / unmount <name>      # 热池与冷库间瞬时切换并同步多端

# 多 Agent 隔离与生命周期管理
ai-core inbox add --client codex --topic "lint" --body "..." --expires 2027-01-31
ai-core unlock && ai-core build && ai-core gate && ai-core lock
ai-core gc --dry-run                             # 预览过期 TTL 文档、悬空软链与外设缓存占用
ai-core restore <query>                          # 从 _graveyard/ 90 天缓冲期一键原地复活

# 可选协议插口
ai-core mcp                                      # 零依赖 stdio JSON-RPC 2.0 MCP 服务
```

> **协议无关性**：MCP（`ai-core mcp`）只是内核对外暴露的众多插口之一，主要用于不具备本地 Shell 能力的客户端；原生适配器、CLI 与 `dist/portable-context.md` 均独立于 MCP 运行。

---

## 架构决策账本（ADR）

关键设计取舍以冻结记录形式留档于 [`docs/adr/`](docs/adr/README.md)：

- [ADR-0001](docs/adr/0001-separate-sovereign-kernel-from-ai-clients.md) — 将厂商无关的个人 AI 内核与无状态客户端解耦
- [ADR-0002](docs/adr/0002-tier-skills-into-active-and-vault-pools.md) — 技能热池软链与零成本冷归档双层架构
- [ADR-0003](docs/adr/0003-enforce-compiled-entrypoints-and-write-isolation.md) — 编译式总入口、只读锁与追加式收件箱写隔离
- [ADR-0004](docs/adr/0004-adopt-deterministic-gc-and-graveyard-lifecycle.md) — 确定性 Mark-Quarantine-Sweep 垃圾回收与 90 天冷墓园恢复

## 开源协议

[MIT](LICENSE)
