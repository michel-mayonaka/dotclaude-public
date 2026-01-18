# サブコマンド: cheatsheet

トピックの要点を簡潔にまとめたチートシート/リファレンスを作成する。

## 引数

- `<topic>`: チートシートを作成するトピック（必須）

## deep-dive との違い

| 項目 | deep-dive | cheatsheet |
|------|-----------|------------|
| 目的 | 深い理解 | クイックリファレンス |
| 出力量 | 詳細（5-10ページ） | 簡潔（1-2ページ） |
| 構造 | 網羅的な解説 | 表・箇条書き中心 |
| 対象者 | 実装者・専門家 | 日常的に参照する人 |

## 手順（MUST実行）

### Step 1: 範囲の確認

**AskUserQuestion** で範囲を明確化（必要に応じて）：

```
確認すべき内容:
- 「<topic>のチートシートを作成しますが、特にカバーしたい範囲はありますか？」
- 「基本構文 / API / コマンド / 設定オプション など」
```

### Step 2: 情報収集

**WebSearch** / **WebFetch** で公式ドキュメントから情報を収集：

```
検索クエリ例:
- "<topic> cheatsheet"
- "<topic> quick reference"
- "<topic> syntax"
- "<topic> commands list"
```

### Step 3: チートシートの作成

以下の構造でまとめる：

```markdown
---
prompt: "<ユーザーが指定した元のプロンプト>"
date: <YYYY-MM-DD HH:MM形式の現在日時>
skill: research/cheatsheet
skill_version: <SKILL.md の version フィールドの値>
skill_hash: <git log -1 --format=%h -- .claude/skills/research/cheatsheet.md の出力>
model: <実行中のモデルID（例: claude-opus-4-5-20251101）>
tags:                           # 必須: カテゴリ/トピック形式
  - <category>/<topic>          # 例: claude-code/skills
hearing:                        # ヒアリング内容（なければ空配列 []）
  - question: "<質問1>"
    answer: "<回答1>"
---

# <Topic> チートシート

## クイックリファレンス

| 項目 | 内容 |
|------|------|
| 公式ドキュメント | [link](URL) |
| バージョン | <version> |
| ライセンス | <license> |

---

## 基本構文 / 基本コマンド

```<lang>
<よく使う基本パターン>
```

---

## 主要API / オプション

| API/オプション | 説明 | 例 |
|----------------|------|-----|
| `xxx` | <説明> | `example` |
| `yyy` | <説明> | `example` |

---

## よく使うパターン

### パターン1: <名前>

```<lang>
<コード例>
```

### パターン2: <名前>

```<lang>
<コード例>
```

---

## Tips / 注意点

- <tip1>
- <tip2>
- <注意点>

---

## Sources

- [タイトル](URL)
```

### Step 4: ファイル保存

#### 4.1 ディレクトリ確認

```bash
mkdir -p research/cheatsheet
```

#### 4.2 既存ディレクトリ確認

ディレクトリが既に存在する場合は **AskUserQuestion** で上書き確認。

#### 4.3 保存

**Write** ツールでファイルを保存：
- パス: `research/cheatsheet/<topic>/REPORT.md`
- ディレクトリ名: kebab-case（例: `docker/`, `git-commands/`）
- DISCUSSION.md は空ファイルで作成しておく

### Step 5: 完了報告

```
## チートシート作成完了

- **トピック**: <topic>
- **保存先**: research/cheatsheet/<topic>/REPORT.md
- **参照元**: <件数> 件

主な内容:
- <セクション1>
- <セクション2>

詳細は保存したファイルを確認してください。
```

## 完了条件

- [ ] 公式ドキュメント等から情報を収集した
- [ ] 簡潔で見やすい形式にまとめた
- [ ] 表・箇条書きを活用した
- [ ] 参照元URL（Sources）を含めた
- [ ] `research/cheatsheet/<topic>/REPORT.md` に保存した
- [ ] `research/cheatsheet/<topic>/DISCUSSION.md` を作成した
