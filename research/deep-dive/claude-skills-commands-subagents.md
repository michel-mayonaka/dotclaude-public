---
prompt: "claude skills, /command, subagentsの使い分けについての調査"
date: 2026-01-15 13:00
skill: research/deep-dive
skill_hash: N/A
tags:
  - claude-code/skills
  - claude-code/commands
  - claude-code/agents
hearing: []
---

# Claude Code Skills / Commands / Subagents 使い分け 詳細調査レポート

## エグゼクティブサマリー

Claude Codeは、**Skills**（自動実行される専門知識）、**Commands**（明示的に呼び出すテンプレート）、**Subagents**（独立コンテキストを持つ専門エージェント）という3種類の拡張機能を提供している。それぞれ異なる特性を持ち、適切に使い分けることで効率的なワークフローを構築できる。基本方針として**Skillsをメインに使用し**、シンプルな繰り返しタスクにはCommands、高度な権限制御や完全な分離が必要な場合のみSubagentsを使用することが推奨される。

---

## 1. 基本概念

### 1.1 定義と背景

Claude Codeは複数の拡張機能をサポートしており、それらは異なる目的と特性を持つ：

| 種類 | 定義 | 呼び出し方式 |
|------|------|--------------|
| **Skills** | Claudeが自動判断で使用する専門知識・ワークフロー | 自動 or `/skill-name` |
| **Commands** | ユーザーが明示的に呼び出すプロンプトテンプレート | `/command-name` のみ |
| **Subagents** | 独立したコンテキストを持つ専門エージェント | 自動委譲 or 明示指定 |

これらは補完関係にあり、組み合わせて使用することで強力なワークフローを構築できる。

### 1.2 解決する問題

| 課題 | Skills | Commands | Subagents |
|------|--------|----------|-----------|
| 繰り返しタスクの効率化 | △ | ◎ | △ |
| コンテキストの分離 | △ (fork) | ✕ | ◎ |
| 自動化されたワークフロー | ◎ | ✕ | ◎ |
| 複数ファイルの管理 | ◎ | ✕ | ✕ |
| 権限の細かい制御 | △ | △ | ◎ |

### 1.3 主要な構成要素

```
Claude Code 拡張システム
├── Skills/
│   ├── SKILL.md (必須)
│   ├── reference.md (オプション)
│   └── scripts/ (オプション)
├── Commands/
│   └── command-name.md (単一ファイル)
└── Agents/
    └── agent-name.md (単一ファイル)
```

---

## 2. アーキテクチャ / 仕組み

### 2.1 全体構造

```
┌─────────────────────────────────────────────────────────────┐
│                      Claude Code                             │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐   ┌─────────────┐   ┌─────────────┐       │
│  │   Skills    │   │  Commands   │   │  Subagents  │       │
│  │ (Auto/Manual)│   │(Manual only)│   │ (Isolated)  │       │
│  └──────┬──────┘   └──────┬──────┘   └──────┬──────┘       │
│         │                 │                 │               │
│         ↓                 ↓                 ↓               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                 Main Context                          │   │
│  │  (Skills & Commands share, Subagents separate)       │   │
│  └─────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│  Storage Locations:                                         │
│  ~/.claude/{skills,commands,agents}/  ← Personal (Global)   │
│  .claude/{skills,commands,agents}/    ← Project             │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 発見と呼び出しの仕組み

#### Skills の発見
1. Claude Codeが起動時に`~/.claude/skills/`と`.claude/skills/`をスキャン
2. 各スキルの`name`と`description`をシステムプロンプトにロード
3. ユーザーの入力に対して、`description`のセマンティックマッチングで適用判断
4. 関連するスキルを検出すると、`SKILL.md`の内容をコンテキストに注入

#### Commands の発見
1. `/`をタイプすると利用可能なコマンド一覧を表示
2. ユーザーが明示的に`/command-name`で呼び出し
3. マークダウンファイルの内容がプロンプトとして送信

#### Subagents の呼び出し
1. メインのClaudeが`description`に基づいてタスクを委譲
2. または「use the xxx agent」で明示的に指定
3. 独立したコンテキストウィンドウで実行
4. 結果のみがメインコンテキストに返却

### 2.3 Progressive Disclosure（段階的開示）

Skillsの重要な設計原則：

```
起動時: name + description のみロード（軽量）
       ↓
関連性検出: SKILL.md の本文をロード
       ↓
必要に応じて: reference.md や scripts/ を読み込み
```

この設計により、大量のスキルがあってもコンテキストウィンドウを圧迫しない。

---

## 3. 技術的詳細

### 3.1 Skills の実装

#### SKILL.md の構造

```yaml
---
name: my-skill                    # 必須: 識別子（小文字、ハイフン）
description: |                    # 必須: 自動実行の判断に使用
  このスキルの説明。いつ使うべきかを明確に記述。
  キーワードを含めることで発見されやすくなる。
allowed-tools: Read, Grep, Glob   # オプション: 使用可能なツール制限
model: sonnet                     # オプション: 使用するモデル
context: fork                     # オプション: 独立コンテキストで実行
agent: general-purpose            # オプション: fork時のエージェント種別
user-invocable: true              # オプション: falseでメニュー非表示
hooks:                            # オプション: ライフサイクルフック
  PreToolUse: [...]
---

# スキル名

## 概要
スキルの詳細な説明

## 使い方
具体的な使用方法

## 参考資料
詳細は [reference.md](reference.md) を参照。
```

#### ディレクトリ構造

```
skill-name/
├── SKILL.md              # 必須: メインの定義
├── reference.md          # オプション: 追加のドキュメント
├── templates/            # オプション: テンプレートファイル
│   └── template.txt
└── scripts/              # オプション: 実行可能スクリプト
    └── helper.py
```

### 3.2 Commands の実装

#### コマンドファイルの構造

```yaml
---
description: コマンドの説明（/helpで表示）
argument-hint: [issue-number] [priority]  # オプション: 引数のヒント
allowed-tools: Bash(git:*), Read          # オプション: ツール制限
model: claude-3-5-haiku-20241022          # オプション: モデル指定
---

このプロンプトが実行されます。

$ARGUMENTS で全引数を受け取れます。
$1, $2 で個別の引数も取得可能です。
```

#### 配置場所

```
~/.claude/commands/       # 個人用（全プロジェクト共通）
.claude/commands/         # プロジェクト用
```

### 3.3 Subagents の実装

#### エージェントファイルの構造

```yaml
---
name: code-reviewer
description: |
  コードレビューを行うエージェント。
  品質とベストプラクティスをチェック。
tools: Read, Glob, Grep, Bash             # 許可するツール
disallowedTools: Write, Edit              # 禁止するツール（Agentのみ）
model: sonnet                             # 使用モデル
permissionMode: acceptEdits               # 権限モード（Agentのみ）
skills: code-review-skill, security-skill # 注入するスキル（Agentのみ）
---

あなたはコードレビューの専門家です。
以下の観点でレビューを行ってください：

1. コード品質
2. セキュリティ
3. パフォーマンス
```

#### permissionMode オプション

| モード | 説明 | ユースケース |
|--------|------|--------------|
| `default` | 標準的な確認 | 一般的な用途 |
| `acceptEdits` | 編集を自動承認 | 信頼できる定型作業 |
| `dontAsk` | 確認なし（拒否） | 読み取り専用タスク |
| `bypassPermissions` | 全チェック無視 | 完全自動化（危険） |
| `plan` | プランモード | 計画・分析のみ |

### 3.4 ビルトインSubagents

Claude Codeには以下のビルトインエージェントが存在：

| エージェント | 説明 | 主な用途 |
|-------------|------|----------|
| `Explore` | コードベース探索に特化 | ファイル検索、コード理解 |
| `Plan` | 実装計画の策定 | 設計、アーキテクチャ |
| `general-purpose` | 汎用エージェント | 多目的タスク |

---

## 4. 実践ガイド

### 4.1 基本的な実装例

#### シンプルなSkill

```yaml
# ~/.claude/skills/commit-helper/SKILL.md
---
name: commit-helper
description: |
  コミットメッセージの作成を支援。
  「コミット」「commit」というキーワードで自動起動。
---

# コミットヘルパー

## 手順
1. `git diff --staged` で変更を確認
2. 変更内容を要約
3. Conventional Commits形式でメッセージを提案
```

#### シンプルなCommand

```yaml
# ~/.claude/commands/fix-lint.md
---
description: Lintエラーを自動修正
allowed-tools: Bash, Read, Edit
---

プロジェクトのLintエラーを修正してください。
$ARGUMENTS が指定された場合は、そのファイルのみ対象とします。
```

#### シンプルなSubagent

```yaml
# ~/.claude/agents/security-checker.md
---
name: security-checker
description: セキュリティ脆弱性をチェック
tools: Read, Grep, Glob
permissionMode: plan
---

セキュリティ専門家として、以下の観点でコードを分析してください：
- SQLインジェクション
- XSS脆弱性
- 認証・認可の問題
```

### 4.2 高度な実装例

#### Skills + Subagents の連携

```yaml
# ~/.claude/agents/pr-reviewer.md
---
name: pr-reviewer
description: PRの包括的なレビュー
tools: Read, Grep, Glob, Bash
skills: code-style, security-check, performance-tips
permissionMode: plan
---

PRレビュアーとして、注入されたスキルを活用してレビューを行います。
```

#### Commands から Subagents を起動

```yaml
# ~/.claude/commands/deep-review.md
---
description: 詳細なコードレビューを実行
---

以下のファイルについて詳細なレビューを行います: $ARGUMENTS

まず Explore エージェントを使用して関連コードを調査し、
その後、セキュリティ観点とパフォーマンス観点でレビューしてください。
```

### 4.3 ベストプラクティス

#### 1. description は具体的に書く

```yaml
# ❌ 悪い例
description: コードを書く

# ✅ 良い例
description: |
  TypeScriptのReactコンポーネントを作成。
  「コンポーネント作成」「React」「TSX」で自動起動。
  hooks、状態管理、スタイリングのベストプラクティスを適用。
```

#### 2. SKILL.mdは500行以内に

```
SKILL.md (コア指示)
├── 概要: 50行程度
├── 手順: 100行程度
└── 例: 50行程度

reference.md (詳細)
└── 200行以上の詳細説明
```

#### 3. 適切なツール制限

```yaml
# 読み取り専用スキル
allowed-tools: Read, Grep, Glob

# 編集を含むスキル
allowed-tools: Read, Edit, Write, Bash

# 特定のBashコマンドのみ
allowed-tools: Bash(git:*), Bash(npm test:*)
```

---

## 5. 判断フローチャート

### 5.1 基本的な選択フロー

```
┌─────────────────────────────────────────┐
│ 新しい機能を追加したい                    │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 繰り返し実行する単純なタスク？            │
├─ YES ─────────────────────────────────┐ │
│         ↓                             │ │
│   ┌───────────────┐                   │ │
│   │   Command     │                   │ │
│   │ (手軽に作成)   │                   │ │
│   └───────────────┘                   │ │
├─ NO ──────────────────────────────────┘ │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 複数ファイル/自動実行が必要？             │
├─ YES ─────────────────────────────────┐ │
│         ↓                             │ │
│   ┌───────────────┐                   │ │
│   │    Skill      │                   │ │
│   │ (推奨)        │                   │ │
│   └───────────────┘                   │ │
├─ NO ──────────────────────────────────┘ │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│ 独立コンテキスト/高度な権限制御が必要？   │
├─ YES ─────────────────────────────────┐ │
│         ↓                             │ │
│   ┌───────────────┐                   │ │
│   │   Subagent    │                   │ │
│   │ or Skill(fork)│                   │ │
│   └───────────────┘                   │ │
├─ NO ──────────────────────────────────┘ │
│         ↓                               │
│   ┌───────────────┐                     │
│   │    Skill      │                     │
│   │ (デフォルト)   │                     │
│   └───────────────┘                     │
└─────────────────────────────────────────┘
```

### 5.2 詳細な判断基準

| 要件 | Command | Skill | Skill (fork) | Subagent |
|------|---------|-------|--------------|----------|
| 明示的な呼び出しのみ | ◎ | ○ | ○ | ○ |
| 自動実行 | ✕ | ◎ | ◎ | ◎ |
| サポートファイル | ✕ | ◎ | ◎ | ✕ |
| コンテキスト分離 | ✕ | ✕ | ◎ | ◎ |
| permissionMode | ✕ | ✕ | ✕ | ◎ |
| disallowedTools | ✕ | ✕ | ✕ | ◎ |
| Skills注入 | ✕ | ✕ | ✕ | ◎ |
| 作成の手軽さ | ◎ | ○ | ○ | ○ |

---

## 6. パターンとアンチパターン

### 6.1 推奨パターン

#### パターン1: Skillsをベースに構築

**状況**: 新しい機能を追加する場合

```
skill-name/
├── SKILL.md        # コア指示
├── guidelines.md   # 詳細ガイドライン
├── examples/       # 使用例
└── templates/      # テンプレート
```

**利点**: 自動実行 + Progressive Disclosure + 拡張性

#### パターン2: Commands + Subagents のパイプライン

**状況**: 複雑なワークフローを明示的に制御したい

```yaml
# /workflow.md
---
description: 複雑なワークフローを実行
---

1. Explore エージェントでコードベースを調査
2. 調査結果に基づいて実装計画を作成
3. 実装を実行
4. テストを実行して確認
```

**利点**: 明示的な制御 + タスク分離

#### パターン3: Subagents に Skills を注入

**状況**: 特定のエージェントに専門知識を与えたい

```yaml
# security-auditor.md
---
name: security-auditor
skills: owasp-guidelines, secure-coding
permissionMode: plan
---
```

**利点**: 専門知識の再利用 + 権限の分離

### 6.2 アンチパターン

#### アンチパターン1: 巨大なSKILL.md

**問題**: コンテキストウィンドウを圧迫

```yaml
# ❌ 悪い例: 1000行のSKILL.md

# ✅ 良い例: 分割して参照
---
name: my-skill
---
詳細は [guidelines.md](guidelines.md) を参照。
```

#### アンチパターン2: 全てをSubagentに

**問題**: オーバーヘッドが大きい

```yaml
# ❌ 悪い例: 単純なタスクにSubagent
# agents/simple-task.md

# ✅ 良い例: Commandで十分
# commands/simple-task.md
```

#### アンチパターン3: descriptionが曖昧

**問題**: 自動実行が期待通りに動かない

```yaml
# ❌ 悪い例
description: 便利なツール

# ✅ 良い例
description: |
  TypeScriptプロジェクトのテスト作成を支援。
  「テスト作成」「test」「spec」で自動起動。
  Jest、Vitest、playwrightに対応。
```

---

## 7. 制限事項と注意点

### 7.1 既知の制限

| 機能 | 制限 |
|------|------|
| Skills | `allowed-tools`はCLIでのみ有効（SDKでは無効） |
| Commands | 自動実行不可、単一ファイルのみ |
| Subagents | Skillsを自動継承しない、明示的なskills指定が必要 |

### 7.2 よくある問題と解決策

| 問題 | 原因 | 解決策 |
|------|------|--------|
| Skillが自動実行されない | descriptionが不十分 | キーワードを追加 |
| Subagentがスキルを使えない | skills未指定 | frontmatterで明示 |
| コンテキストが汚染される | メイン会話で重い処理 | fork or Subagent使用 |

### 7.3 セキュリティ考慮事項

- `bypassPermissions`は本番環境で使用しない
- 外部スクリプトの実行は慎重に
- センシティブ情報をSKILL.mdに含めない

---

## 8. エコシステムと関連技術

### 8.1 関連ツール・リソース

| リソース | 説明 | URL |
|----------|------|-----|
| Anthropic Skills | 公式スキルリポジトリ | [github.com/anthropics/skills](https://github.com/anthropics/skills) |
| Awesome Claude Skills | コミュニティキュレーション | [github.com/travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) |
| Claude Code Showcase | 包括的な設定例 | [github.com/ChrisWiles/claude-code-showcase](https://github.com/ChrisWiles/claude-code-showcase) |

### 8.2 MCP との関係

```
MCP (Model Context Protocol)
├── 外部ツール・データへの接続を提供
└── Skills: MCPで提供されるツールの「使い方」を教える

例:
- MCP: データベースへの接続
- Skill: そのDBのスキーマとクエリパターン
```

### 8.3 Hooks との統合

Skills内でhooksを定義可能：

```yaml
---
name: auto-format
hooks:
  PostToolUse:
    - matcher: "Edit"
      command: "npm run format"
      once: true
---
```

---

## 9. CLAUDE.md との使い分け

### 9.1 CLAUDE.md の役割

```
CLAUDE.md = プロジェクトの「憲法」
- 短く、常に適用されるルール
- 技術スタック、ディレクトリ構造
- コーディング規約の基本方針
```

### 9.2 使い分けガイド

| 内容 | CLAUDE.md | Skills | Commands |
|------|-----------|--------|----------|
| 技術スタック | ◎ | ✕ | ✕ |
| コーディング規約 | ◎ (概要) | ◎ (詳細) | ✕ |
| ワークフロー | ✕ | ◎ | ◎ |
| 繰り返しタスク | ✕ | △ | ◎ |

---

## 10. まとめと推奨事項

### 10.1 総評

Claude Codeの3つの拡張機能は、それぞれ明確な役割を持つ：

- **Skills**: メインの拡張手段。自動実行 + サポートファイル
- **Commands**: シンプルな繰り返しタスク用ショートカット
- **Subagents**: 独立性と高度な権限制御が必要な場合

### 10.2 推奨される使用方針

```
基本方針:
1. まずSkillsで実装を検討
2. 単純な繰り返しタスク → Command
3. コンテキスト分離が必要 → Skill (context: fork)
4. 高度な権限制御が必要 → Subagent
```

### 10.3 クイックリファレンス

| 要件 | 推奨 |
|------|------|
| 「〜するたびに実行」 | Command |
| 「〜の時に自動で」 | Skill |
| 「専門家に任せたい」 | Subagent |
| 「複数ファイルで管理」 | Skill |
| 「権限を制限したい」 | Subagent |

### 10.4 次のステップ

1. 既存のワークフローを分析し、どれが適切か判断
2. 最もシンプルな形（Command）から始める
3. 複雑化したらSkillに昇格
4. 必要に応じてSubagentで分離

---

## 参考リソース

### 公式ドキュメント

- [Agent Skills - Claude Code Docs](https://code.claude.com/docs/en/skills)
- [Slash Commands - Claude Code Docs](https://code.claude.com/docs/en/slash-commands)
- [Create custom subagents - Claude Code Docs](https://code.claude.com/docs/en/sub-agents)
- [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)
- [Claude Code: Best practices for agentic coding](https://www.anthropic.com/engineering/claude-code-best-practices)

### コミュニティリソース

- [Claude Code customization guide | alexop.dev](https://alexop.dev/posts/claude-code-customization-guide-claudemd-skills-subagents/)
- [When to Use Claude Code Skills vs Commands vs Agents | Daniel Miessler](https://danielmiessler.com/blog/when-to-use-skills-vs-commands-vs-agents)
- [Claude Agent Skills: A First Principles Deep Dive](https://leehanchung.github.io/blogs/2025/10/26/claude-skills-deep-dive/)
- [Understanding Claude Code's Full Stack | alexop.dev](https://alexop.dev/posts/understanding-claude-code-full-stack/)

### GitHubリポジトリ

- [anthropics/skills](https://github.com/anthropics/skills) - 公式スキルリポジトリ
- [ChrisWiles/claude-code-showcase](https://github.com/ChrisWiles/claude-code-showcase) - 包括的な設定例
- [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) - コミュニティキュレーション

---

## Sources

- [Agent Skills - Claude Code Docs](https://code.claude.com/docs/en/skills)
- [Slash Commands - Claude Code Docs](https://code.claude.com/docs/en/slash-commands)
- [Create custom subagents - Claude Code Docs](https://code.claude.com/docs/en/sub-agents)
- [Equipping agents for the real world with Agent Skills | Anthropic](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)
- [Claude Code customization guide | alexop.dev](https://alexop.dev/posts/claude-code-customization-guide-claudemd-skills-subagents/)
- [When to Use Claude Code Skills vs Commands vs Agents | Daniel Miessler](https://danielmiessler.com/blog/when-to-use-skills-vs-commands-vs-agents)
- [Understanding Claude Code: Skills vs Commands vs Subagents vs Plugins](https://www.youngleaders.tech/p/claude-skills-commands-subagents-plugins)
- [Claude Agent Skills: A First Principles Deep Dive](https://leehanchung.github.io/blogs/2025/10/26/claude-skills-deep-dive/)
- [GitHub - anthropics/skills](https://github.com/anthropics/skills)
- [Skills explained | Claude Blog](https://www.claude.com/blog/skills-explained)
- [Understanding Claude Code's Full Stack | alexop.dev](https://alexop.dev/posts/understanding-claude-code-full-stack/)
- [GitHub - ChrisWiles/claude-code-showcase](https://github.com/ChrisWiles/claude-code-showcase)
