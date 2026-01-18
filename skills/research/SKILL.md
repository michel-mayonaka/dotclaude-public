---
name: research
description: 技術調査を支援する。ライブラリ比較、公式ドキュメント分析、トラブルシュート支援など。「〜について調べて」「〜を比較して」などで使用。
user-invocable: true
allowed-tools:
  - WebSearch
  - WebFetch
  - Read
  - Write
  - Glob
  - Grep
  - AskUserQuestion
  - TodoWrite
---

# 技術調査スキル

技術調査を支援し、結果を `research/` ディレクトリに保存する。

## 使い方

| コマンド | 説明 |
|----------|------|
| `/dot-research explore <topic>` | トピックの概要調査 |
| `/dot-research deep-dive <topic>` | トピックの詳細調査（深掘り） |
| `/dot-research compare <A> vs <B>` | 技術比較 |
| `/dot-research docs <url/library>` | ドキュメント分析 |
| `/dot-research debug <issue>` | トラブルシュート支援 |

## ワークフロー

```
調査依頼 → サブコマンド実行 → Web検索/分析 → research/<name>.md に保存 → 完了報告
```

## サブコマンド詳細

- [explore.md](./explore.md) - トピック概要調査の詳細手順
- [deep-dive.md](./deep-dive.md) - トピック詳細調査の詳細手順
- [compare.md](./compare.md) - 技術比較の詳細手順
- [docs.md](./docs.md) - ドキュメント分析の詳細手順
- [debug.md](./debug.md) - トラブルシュート支援の詳細手順

## ルール

- **出力先**: `research/<カテゴリ>/` ディレクトリ（カテゴリはタグの最初の要素で決定）
- **ファイル名**: kebab-case（例: `react-hooks.md`, `vite-vs-webpack.md`）
- **既存ファイル**: 上書き前に確認する
- **Sources**: 参照元URLを必ず含める
- **タグ**: front-matter に `tags` を必須で含める（詳細は下記）
- **ヒアリング記録**: AskUserQuestion で質問した内容と回答は必ず front-matter の `hearing` に記録する

## タグ管理

### タグ形式

`カテゴリ/トピック` 形式（kebab-case）で記述する。複数タグ可。

```yaml
tags:
  - ai-tools/notebooklm
  - dev-workflow/git
```

### カテゴリ一覧

| カテゴリ | 説明 | 例 |
|----------|------|-----|
| `claude-code` | Claude Code関連 | claude-code/skills, claude-code/memory |
| `ai-tools` | AI/LLMツール全般 | ai-tools/notebooklm, ai-tools/chatgpt |
| `infra` | インフラ・ネットワーク | infra/tailscale, infra/docker |
| `dev-workflow` | 開発ワークフロー | dev-workflow/git, dev-workflow/ci-cd |
| `knowledge` | ナレッジ・ドキュメント管理 | knowledge/gitbook, knowledge/notion |
| `misc` | その他 | misc/anime, misc/general |

### 配置ルール

- **最初のタグのカテゴリ**でディレクトリを決定
- 例: `tags: [ai-tools/notebooklm, dev-workflow/git]` → `research/ai-tools/` に配置
- INDEX.md では全てのタグからファイルを参照可能
