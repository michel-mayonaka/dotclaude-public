# サブコマンド: explore

トピックの概要を調査し、主要な情報源をまとめる。

## 引数

- `<topic>`: 調査するトピック（必須）

## 手順（MUST実行）

### Step 1: トピックの確認

ユーザーが指定したトピックを確認し、必要に応じて範囲を明確化する。

```
例: AskUserQuestion で確認すべき内容
- 「〇〇について調査しますが、特に知りたい観点はありますか？」
- 「技術的な詳細 / 入門レベル / 実践的な使い方、どれを重視しますか？」
```

### Step 2: Web検索

**WebSearch** で以下の観点から調査：

1. **公式情報**: 公式サイト、公式ドキュメント
2. **概要・入門**: 基本概念、特徴、ユースケース
3. **最新動向**: 最新バージョン、ロードマップ、コミュニティ動向
4. **評価・比較**: 他技術との比較、採用事例

```
検索クエリ例:
- "<topic> official documentation"
- "<topic> getting started"
- "<topic> 2024 2025" (最新情報)
- "<topic> use cases examples"
```

### Step 3: 情報の整理

収集した情報を以下の構造でまとめる：

```markdown
---
prompt: "<ユーザーが指定した元のプロンプト>"
date: <YYYY-MM-DD HH:MM形式の現在日時>
skill: research/explore
skill_version: <SKILL.md の version フィールドの値>
skill_hash: <git log -1 --format=%h -- .claude/skills/research/explore.md の出力>
model: <実行中のモデルID（例: claude-opus-4-5-20251101）>
tags:                           # 必須: カテゴリ/トピック形式
  - <category>/<topic>          # 例: ai-tools/notebooklm
hearing:                        # ヒアリング内容（なければ空配列 []）
  - question: "<質問1>"
    answer: "<回答1>"
  - question: "<質問2>"
    answer: "<回答2>"
---

# <Topic> 調査レポート

## 概要

<トピックの簡潔な説明（2-3文）>

## 主な特徴

- <特徴1>
- <特徴2>
- <特徴3>

## ユースケース

- <ユースケース1>
- <ユースケース2>

## 公式リソース

- [公式サイト](URL)
- [ドキュメント](URL)
- [GitHub](URL)

## 関連技術・代替案

- <関連技術1>
- <関連技術2>

## Sources

- [タイトル](URL)
- [タイトル](URL)
```

### Step 4: ファイル保存

#### 4.1 ディレクトリ確認

```bash
mkdir -p research/explore
```

#### 4.2 既存ディレクトリ確認

ディレクトリが既に存在する場合は **AskUserQuestion** で上書き確認：

```
「research/explore/<topic>/ が既に存在します。上書きしますか？」
```

#### 4.3 保存

**Write** ツールでファイルを保存：
- パス: `research/explore/<topic>/REPORT.md`
- ディレクトリ名: kebab-case（例: `react-hooks/`, `typescript-generics/`）
- DISCUSSION.md は空ファイルで作成しておく

### Step 5: 完了報告

```
## 調査完了

- **トピック**: <topic>
- **保存先**: research/explore/<topic>/REPORT.md
- **参照元**: <件数> 件

主なポイント:
- <ポイント1>
- <ポイント2>

詳細は保存したファイルを確認してください。
```

## 完了条件

- [ ] Web検索で情報を収集した
- [ ] 概要、特徴、ユースケースをまとめた
- [ ] 参照元URL（Sources）を含めた
- [ ] `research/explore/<topic>/REPORT.md` に保存した
- [ ] `research/explore/<topic>/DISCUSSION.md` を作成した
