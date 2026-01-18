# サブコマンド: docs

指定されたURL/ライブラリの公式ドキュメントを分析し、主要な概念をまとめる。

## 引数

- `<url/library>`: 分析対象のURLまたはライブラリ名（必須）

## 手順（MUST実行）

### Step 1: 対象の特定

#### URL指定の場合

指定されたURLを直接分析対象とする。

#### ライブラリ名指定の場合

**WebSearch** で公式ドキュメントURLを特定：

```
検索クエリ例:
- "<library> official documentation"
- "<library> docs"
- "<library> API reference"
```

### Step 2: ドキュメント取得

**WebFetch** で公式ドキュメントを取得：

1. **トップページ/概要**: 全体像の把握
2. **Getting Started**: 基本的な使い方
3. **API Reference**: 主要なAPI
4. **Examples**: 実践的な使用例

```
例: WebFetch のプロンプト
- 「このドキュメントの主要な概念と構造を抽出してください」
- 「このAPIの主要なメソッドとその用途を抽出してください」
```

### Step 3: 情報の整理

以下の構造でまとめる：

```markdown
---
prompt: "<ユーザーが指定した元のプロンプト>"
date: <YYYY-MM-DD HH:MM形式の現在日時>
skill: research/docs
skill_version: <SKILL.md の version フィールドの値>
skill_hash: <git log -1 --format=%h -- .claude/skills/research/docs.md の出力>
model: <実行中のモデルID（例: claude-opus-4-5-20251101）>
tags:                           # 必須: カテゴリ/トピック形式
  - <category>/<topic>          # 例: ai-tools/langchain
hearing:                        # ヒアリング内容（なければ空配列 []）
  - question: "<質問1>"
    answer: "<回答1>"
  - question: "<質問2>"
    answer: "<回答2>"
---

# <Library> ドキュメント分析

## 基本情報

- **ライブラリ名**: <name>
- **バージョン**: <version>（確認できた場合）
- **公式ドキュメント**: [URL](URL)

## 概要

<ライブラリの目的と主な機能（2-3文）>

## インストール

```bash
<インストールコマンド>
```

## 主要な概念

### <概念1>

<説明>

### <概念2>

<説明>

## 主要API

| API/メソッド | 説明 | 使用例 |
|--------------|------|--------|
| `method1()` | <説明> | `example` |
| `method2()` | <説明> | `example` |

## 基本的な使い方

```javascript
// または適切な言語
<基本的なコード例>
```

## よくあるパターン

### パターン1: <名前>

```javascript
<コード例>
```

### パターン2: <名前>

```javascript
<コード例>
```

## 注意点・ベストプラクティス

- <注意点1>
- <注意点2>

## 関連リンク

- [Getting Started](URL)
- [API Reference](URL)
- [Examples](URL)

## Sources

- [タイトル](URL)
- [タイトル](URL)
```

### Step 4: ファイル保存

#### 4.1 ディレクトリ確認

```bash
mkdir -p research/docs
```

#### 4.2 既存ディレクトリ確認

ディレクトリが既に存在する場合は **AskUserQuestion** で上書き確認。

#### 4.3 保存

**Write** ツールでファイルを保存：
- パス: `research/docs/<library>/REPORT.md`
- ディレクトリ名: kebab-case（例: `react/`, `prisma/`）
- DISCUSSION.md は空ファイルで作成しておく

### Step 5: 完了報告

```
## ドキュメント分析完了

- **ライブラリ**: <library>
- **保存先**: research/docs/<library>/REPORT.md
- **参照元**: <件数> 件

主なポイント:
- <主要な概念1>
- <主要な概念2>
- <よく使うAPI>

詳細は保存したファイルを確認してください。
```

## 完了条件

- [ ] 公式ドキュメントを取得した
- [ ] 主要な概念をまとめた
- [ ] 主要APIを整理した
- [ ] 基本的な使い方を含めた
- [ ] 参照元URL（Sources）を含めた
- [ ] `research/docs/<library>/REPORT.md` に保存した
- [ ] `research/docs/<library>/DISCUSSION.md` を作成した
