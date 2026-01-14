# dotclaude

Claude Code用のskills、commands、subagentsを管理するリポジトリ。

## ディレクトリ構成

- `commands/` - カスタムコマンド定義
- `skills/` - スキル定義
- `subagents/` - サブエージェント定義

## セットアップ

```bash
./setup.sh
```

`~/.claude/` 配下にシンボリックリンクを作成する。

## 命名規則

すべてのファイルには `dot-` prefixを付ける。

- commands: `dot-<name>.md` → 呼び出し: `/dot-<name>`
- skills: `dot-<name>.md` → 呼び出し: `/dot-<name>`
- subagents: `dot-<name>.md`

例:
- `commands/dot-create-skill.md` → `/dot-create-skill`
- `skills/dot-review.md` → `/dot-review`
