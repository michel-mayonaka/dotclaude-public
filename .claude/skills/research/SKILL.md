---
name: research
version: v1.2.0
description: 技術調査を支援する。ライブラリ比較、公式ドキュメント分析、トラブルシュート支援など。「〜について調べて」「〜を比較して」などで使用。
user-invocable: true
allowed-tools:
  - WebSearch
  - WebFetch
  - Read
  - Write
  - Glob
  - Grep
  - Bash
  - Edit
  - AskUserQuestion
  - TodoWrite
---

# 技術調査スキル

技術調査を支援し、結果を `research/` ディレクトリに保存する。

## 使い方

| コマンド | 説明 | 出力先 |
|----------|------|--------|
| `/research explore <topic>` | トピックの概要調査 | `research/explore/` |
| `/research deep-dive <topic>` | トピックの詳細調査（深掘り） | `research/deep-dive/` |
| `/research compare <A> vs <B>` | 技術比較 | `research/compare/` |
| `/research docs <url/library>` | ドキュメント分析 | `research/docs/` |
| `/research debug <issue>` | トラブルシュート支援 | `research/debug/` |
| `/research cheatsheet <topic>` | チートシート/リファレンス作成 | `research/cheatsheet/` |
| `/research skill-update` | このスキル自体の改善（ADR作成→実装） | `adr/` |

## ディレクトリ構造

```
research/
├── INDEX.md              # タグ別インデックス（自動生成）
├── explore/              # 概要調査
│   └── <topic>/
│       ├── REPORT.md     # レポート本体
│       └── DISCUSSION.md # 議論・追加情報
├── deep-dive/            # 詳細調査
│   └── <topic>/
│       ├── REPORT.md
│       └── DISCUSSION.md
├── compare/              # 技術比較
├── docs/                 # ドキュメント分析
├── debug/                # デバッグ調査
└── cheatsheet/           # チートシート/リファレンス
```

## ワークフロー

```
調査依頼 → サブコマンド実行 → Web検索/分析 → research/<subcommand>/<topic>/REPORT.md に保存 → 完了報告
```

## サブコマンド詳細

### 調査系
- [explore.md](./explore.md) - トピック概要調査の詳細手順
- [deep-dive.md](./deep-dive.md) - トピック詳細調査の詳細手順
- [compare.md](./compare.md) - 技術比較の詳細手順
- [docs.md](./docs.md) - ドキュメント分析の詳細手順
- [debug.md](./debug.md) - トラブルシュート支援の詳細手順
- [cheatsheet.md](./cheatsheet.md) - チートシート/リファレンス作成の詳細手順

### メタ系
- [skill-update.md](./skill-update.md) - このスキル自体の改善・更新

## ルール

- **出力先**: `research/<サブコマンド>/<topic>/REPORT.md`
- **ディレクトリ名**: kebab-case（例: `tailscale/`, `react-vs-vue/`）
- **ファイル構成**:
  - `REPORT.md`: レポート本体
  - `DISCUSSION.md`: 議論・追加調査・フォローアップ
- **既存ディレクトリ**: 上書き前に確認する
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
| `reference` | リファレンス・仕様 | reference/api, reference/config |
| `misc` | その他 | misc/anime, misc/general |

### INDEX.md

- 全ファイルをタグ別にグルーピング
- `scripts/generate-research-index.py` で自動生成
- 同じファイルが複数タグセクションに表示される
