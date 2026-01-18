---
prompt: ""
date: 2026-01-18 21:10
skill: research/cheatsheet
skill_hash: ""
tags:
  - claude-code/commands
  - claude-code/skills
  - claude-code/agents
hearing: []
---

# Claude Code カスタマイズガイド

Claude Codeのcommands、skills、agentsの仕様と使い分けをまとめたナレッジベース。

## クイックリファレンス

| 項目 | 内容 |
|------|------|
| 公式ドキュメント | [Commands](https://docs.anthropic.com/en/docs/claude-code/slash-commands) / [Skills](https://docs.anthropic.com/en/docs/claude-code/skills) / [Agents](https://docs.anthropic.com/en/docs/claude-code/sub-agents) |

---

## 概要

| 種類 | 格納先 | 構造 | 呼び出し | コンテキスト |
|------|--------|------|----------|--------------|
| Commands | `.claude/commands/` | 単一ファイル | `/xxx`（明示的のみ） | メイン会話 |
| Skills | `.claude/skills/` | ディレクトリ | `/xxx` or 自動実行 | メイン会話 or fork |
| Agents | `.claude/agents/` | 単一ファイル | 自動委譲 or 明示指定 | 独立 |

**推奨**: 基本はSkillsを使用。高度な権限制御が必要な場合のみAgents。

---

## Commands

公式ドキュメント: https://docs.anthropic.com/en/docs/claude-code/slash-commands

### 特徴

- **単一ファイル**（`command-name.md`）
- **明示的呼び出しのみ**（Claudeは自動実行しない）
- シンプルなプロンプトテンプレート向け

### ファイル形式

```yaml
---
description: コマンドの説明
allowed-tools: Bash, Read, Write
model: sonnet
---

プロンプト内容
$ARGUMENTS で引数を受け取れる
```

### 配置場所

```
~/.claude/commands/     # 個人用（全プロジェクト共通）
.claude/commands/       # プロジェクト用
```

---

## Skills

公式ドキュメント: https://docs.anthropic.com/en/docs/claude-code/skills

### 特徴

- **ディレクトリ構造必須**（`skill-name/SKILL.md`）
- **自動実行**（descriptionでClaudeが判断）+ 明示呼び出し可能
- サポートファイル対応（Progressive Disclosure）
- `context: fork` で独立コンテキスト実行可能

### ファイル構造

```
skill-name/
├── SKILL.md          # 必須
├── reference.md      # オプション（リンクで参照）
└── scripts/
    └── helper.py     # オプション（実行用）
```

### SKILL.md フォーマット

```yaml
---
name: skill-name              # 必須（小文字、ハイフン、数字のみ）
description: 説明              # 必須（自動実行の判断に使用）
allowed-tools: Read, Grep     # オプション
model: sonnet                 # オプション
context: fork                 # オプション（独立コンテキスト）
agent: general-purpose        # オプション（fork時のエージェント種別）
user-invocable: true          # オプション（falseでメニュー非表示）
hooks:                        # オプション
  PreToolUse: [...]
---

# 本文（Markdown）

詳細は [reference.md](reference.md) を参照。
```

### 主要オプション

| オプション | 説明 |
|-----------|------|
| `user-invocable: false` | スラッシュメニューから非表示（自動実行は可能） |
| `context: fork` | 独立したサブエージェントとして実行 |
| `agent` | fork時に使用するエージェント（Explore, Plan, general-purpose等） |
| `allowed-tools` | 許可なく使えるツールを制限 |
| `disable-model-invocation: true` | Claudeの自動呼び出しを禁止 |

### 配置場所

```
~/.claude/skills/       # 個人用（全プロジェクト共通）
.claude/skills/         # プロジェクト用
```

---

## Agents

公式ドキュメント: https://docs.anthropic.com/en/docs/claude-code/sub-agents

### 特徴

- **単一ファイル**（`agent-name.md`）
- **独立コンテキスト**（会話履歴が分離）
- **高度な権限制御**（permissionMode, disallowedTools）
- 特定AgentにのみSkillsを注入可能

### ファイル形式

```yaml
---
name: agent-name
description: エージェントの説明
tools: Read, Edit, Bash
disallowedTools: Write
model: sonnet
permissionMode: acceptEdits
skills: skill1, skill2
---

システムプロンプト（エージェントの役割・指示）
```

### Agents固有の機能（Skillsでは不可）

| 機能 | 説明 |
|------|------|
| `permissionMode` | 権限制御（default, acceptEdits, bypassPermissions, plan等） |
| `disallowedTools` | ツールのブラックリスト指定 |
| `skills` | 特定のSkillsのみをこのAgentに注入 |

### permissionMode 一覧

| モード | 説明 |
|--------|------|
| `default` | 標準的なパーミッション確認 |
| `acceptEdits` | ファイル編集を自動承認 |
| `dontAsk` | パーミッション確認なし（拒否） |
| `bypassPermissions` | 全チェック無視（危険） |
| `plan` | プランモード（読み取り専用） |

### 配置場所

```
~/.claude/agents/       # 個人用（全プロジェクト共通）
.claude/agents/         # プロジェクト用
```

---

## 使い分けフローチャート

```
同じ処理を繰り返し実行？ かつ シンプルなテンプレート？
├─ YES → Command（手軽さ優先）
└─ NO
   ↓
複数ファイル or サポートファイルが必要？ or 自動実行したい？
├─ YES → Skill
└─ NO
   ↓
高度な権限制御が必要？（permissionMode, disallowedTools, skills注入）
├─ YES → Agent
└─ NO → Skill（context: fork で独立実行も可能）
```

---

## Skills vs Agents 比較表

| 機能 | Skills | Skills (fork) | Agents |
|------|--------|---------------|--------|
| 自動実行 | ✅ | ✅ | ✅ |
| 明示呼び出し | ✅ | ✅ | ✅ |
| 独立コンテキスト | ❌ | ✅ | ✅ |
| allowed-tools | ✅ | ✅ | ✅ |
| disallowedTools | ❌ | ❌ | ✅ |
| permissionMode | ❌ | ❌ | ✅ |
| skills注入 | ❌ | ❌ | ✅ |
| サポートファイル | ✅ | ✅ | ❌ |

---

## 実践的な推奨構成

```
~/.claude/
├── commands/           # シンプルなテンプレート（必要なら）
├── skills/             # メインで使用
│   └── dot-xxx/
│       └── SKILL.md
└── agents/             # 高度な権限制御が必要な場合のみ
```

**基本方針**: Skillsに統一し、Commandsは必要に応じて。Agentsは高度なユースケースのみ。

---

## Tips / 注意点

- Commands: 単一ファイルで手軽だが、自動実行されない
- Skills: 基本はこれを使う。`context: fork`で独立コンテキストも可能
- Agents: permissionModeやdisallowedToolsが必要な場合のみ

---

## Sources

- [Slash Commands](https://docs.anthropic.com/en/docs/claude-code/slash-commands)
- [Skills](https://docs.anthropic.com/en/docs/claude-code/skills)
- [Sub-agents](https://docs.anthropic.com/en/docs/claude-code/sub-agents)
