---
name: dot-issue
description: issueになる前の気づきやアイデアを対話的にヒアリングし、GitHub issueとして作成する。「draft作りたい」「アイデアをissueにしたい」などで使用。
user-invocable: true
allowed-tools:
  - AskUserQuestion
  - Bash
  - Read
  - Glob
  - Grep
  - Edit
  - Write
  - TodoWrite
  - Task
---

# Issue管理スキル

issueの作成から作業実行・完了までを管理する。

## 使い方

| コマンド | 説明 |
|----------|------|
| `/dot-issue create` | 新しいissueを対話的に作成 |
| `/dot-issue list` | issue一覧を表示 |
| `/dot-issue run <number>` | 指定issueの作業を実行 |

## ワークフロー

```
気づき → /dot-issue create → /dot-issue run #123 → PR作成 → マージ → Issue自動クローズ
```

### run の詳細フロー

```
Issue確認 → プランニング → worktree作成 → Taskツールで実装 → コミット → PR作成 → worktree削除
```

- **worktree**: `/tmp/<repo>-<branch>` に作成し、メインの作業を中断せずに並行作業
- **ブランチ**: ラベルから自動判定（enhancement→feat/, bug→fix/, etc.）
- **実装**: Taskツールでworktree内の作業を委譲
- **PR作成後**: worktreeを自動削除

## サブコマンド詳細

- [create.md](./create.md) - issue作成の詳細手順
- [list.md](./list.md) - issue一覧表示の詳細手順
- [run.md](./run.md) - 作業実行の詳細手順

## ルール

- `create`: 最低限「タイトル」と「背景」は必須
- `run`: コミットメッセージに必ず `Closes #<number>` を含める
- 作業中に問題があればユーザーに相談する
