# dotclaude

Claude Code用のcommands、skills、agentsを管理するリポジトリ。

## ディレクトリ構成

- `commands/` - カスタムコマンド定義
- `skills/` - スキル定義
- `agents/` - カスタムエージェント定義
- `research/` - 技術調査結果（詳細は [research/cheatsheet/claude-code-customization.md](research/cheatsheet/claude-code-customization.md)）

## セットアップ

```bash
./setup.sh
```

`~/.claude/` 配下にシンボリックリンクを作成する。

## コミットルール

このリポジトリでコミットする際は必ず `/commit` を使用すること。
整合性チェック＋pushまでを自動で行う。

## 命名規則

### `dot-` prefix の意味

- `dot-` prefix: **グローバルスキル**（`~/.claude/skills/` に配置、全リポジトリで使用可能）
- prefix なし: **リポジトリ固有スキル**（`.claude/skills/` に配置、該当リポジトリのみで使用）

### 構造

- commands: `<name>.md` または `dot-<name>.md` → 呼び出し: `/<name>` または `/dot-<name>`
- skills: `<name>/SKILL.md` または `dot-<name>/SKILL.md` → 呼び出し: `/<name>` または `/dot-<name>`
- agents: `<name>.md` または `dot-<name>.md`

### 例

グローバルスキル（`~/.claude/skills/` に配置）:
- `skills/dot-issue/SKILL.md` → `/dot-issue`
- `skills/dot-create-skill/SKILL.md` → `/dot-create-skill`

リポジトリ固有スキル（`.claude/skills/` に配置）:
- `.claude/skills/commit/SKILL.md` → `/commit`
- `.claude/skills/research/SKILL.md` → `/research`

## Commands / Skills / Agents の使い分け

| 種類 | 呼び出し | コンテキスト | 用途 |
|------|----------|--------------|------|
| Commands | `/xxx`（明示的のみ） | メイン会話 | シンプルなプロンプトテンプレート |
| Skills | `/xxx` または自動実行 | メイン会話 | 複数ファイル対応の専門知識・ワークフロー |
| Agents | 自動委譲 または明示指定 | 独立 | 専門家ロール、タスク隔離 |

### Commands

**明示的に `/command-name` で呼び出すプロンプトテンプレート。**

- 単一のMarkdownファイル
- ユーザーが実行タイミングを制御
- Claudeは自動実行しない

公式ドキュメント: https://docs.anthropic.com/en/docs/claude-code/slash-commands

### Skills

**Claudeが自動判断して実行する専門知識。明示的な呼び出しも可能。**

- ディレクトリ構造（`SKILL.md` 必須 + サポートファイル）
- `description` に基づいてClaudeが自動で使用判断
- `/skill-name` での明示的呼び出しも可能

公式ドキュメント: https://docs.anthropic.com/en/docs/claude-code/skills

### Agents

**独立したコンテキストを持つ専門エージェント。**

- 独立した会話履歴（メイン会話に混在しない）
- ツール・モデルの制限が可能
- Claudeが自動で委譲、または「use the xxx agent」で明示指定

公式ドキュメント: https://docs.anthropic.com/en/docs/claude-code/sub-agents

### 選択フロー

```
同じ処理を繰り返し実行？
├─ YES → Command
└─ NO → 複数ファイル・スクリプトが必要？
   ├─ YES → Skill
   └─ NO → 独立コンテキストが必要？
      ├─ YES → Agent
      └─ NO → Command or Skill
```
