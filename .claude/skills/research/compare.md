# サブコマンド: compare

2つ以上の技術/ライブラリを比較し、表形式でまとめる。

## 引数

- `<A> vs <B>`: 比較対象（必須、3つ以上も可）

## 手順（MUST実行）

### Step 1: 比較対象の確認

ユーザーが指定した比較対象を確認し、比較観点を明確化する。

```
例: AskUserQuestion で確認すべき内容
- 「<A> と <B> を比較しますが、特に重視する観点はありますか？」
- 「パフォーマンス / 学習コスト / エコシステム など」
- 「想定しているユースケースはありますか？」
```

### Step 2: 個別調査

各技術について **WebSearch** で調査：

```
検索クエリ例:
- "<A> vs <B>"
- "<A> vs <B> comparison 2024 2025"
- "<A> pros cons"
- "<B> pros cons"
- "<A> <B> benchmark performance"
```

### Step 3: 比較観点の整理

一般的な比較観点：

| 観点 | 説明 |
|------|------|
| パフォーマンス | 速度、メモリ使用量 |
| 学習コスト | ドキュメント、コミュニティ |
| エコシステム | プラグイン、拡張性 |
| 保守性 | 更新頻度、後方互換性 |
| 採用実績 | 企業採用、GitHub stars |
| ライセンス | OSS ライセンス種別 |

### Step 4: 比較表の作成

以下の構造でまとめる：

```markdown
---
prompt: "<ユーザーが指定した元のプロンプト>"
date: <YYYY-MM-DD HH:MM形式の現在日時>
skill: research/compare
skill_version: <SKILL.md の version フィールドの値>
skill_hash: <git log -1 --format=%h -- .claude/skills/research/compare.md の出力>
model: <実行中のモデルID（例: claude-opus-4-5-20251101）>
tags:                           # 必須: カテゴリ/トピック形式
  - <category>/<topic-a>        # 例: ai-tools/react
  - <category>/<topic-b>        # 例: ai-tools/vue
hearing:                        # ヒアリング内容（なければ空配列 []）
  - question: "<質問1>"
    answer: "<回答1>"
  - question: "<質問2>"
    answer: "<回答2>"
---

# <A> vs <B> 比較

## 概要

| 項目 | <A> | <B> |
|------|-----|-----|
| 公式サイト | [link](URL) | [link](URL) |
| GitHub Stars | X | Y |
| ライセンス | MIT | Apache 2.0 |
| 初回リリース | YYYY年 | YYYY年 |

## 詳細比較

| 観点 | <A> | <B> |
|------|-----|-----|
| パフォーマンス | <評価・説明> | <評価・説明> |
| 学習コスト | <評価・説明> | <評価・説明> |
| エコシステム | <評価・説明> | <評価・説明> |
| 保守性 | <評価・説明> | <評価・説明> |
| 採用実績 | <評価・説明> | <評価・説明> |

## それぞれの強み

### <A> の強み

- <強み1>
- <強み2>

### <B> の強み

- <強み1>
- <強み2>

## ユースケース別推奨

| ユースケース | 推奨 | 理由 |
|--------------|------|------|
| <ケース1> | <A> or <B> | <理由> |
| <ケース2> | <A> or <B> | <理由> |

## 結論

<総評と選択指針>

## Sources

- [タイトル](URL)
- [タイトル](URL)
```

### Step 5: ファイル保存

#### 5.1 ディレクトリ確認

```bash
mkdir -p research/compare
```

#### 5.2 既存ディレクトリ確認

ディレクトリが既に存在する場合は **AskUserQuestion** で上書き確認。

#### 5.3 保存

**Write** ツールでファイルを保存：
- パス: `research/compare/<a>-vs-<b>/REPORT.md`
- ディレクトリ名: kebab-case、アルファベット順（例: `react-vs-vue/`, `npm-vs-pnpm-vs-yarn/`）
- DISCUSSION.md は空ファイルで作成しておく

### Step 6: 完了報告

```
## 比較完了

- **比較対象**: <A> vs <B>
- **保存先**: research/compare/<a>-vs-<b>/REPORT.md
- **参照元**: <件数> 件

結論:
<簡潔な総評>

詳細は保存したファイルを確認してください。
```

## 完了条件

- [ ] 各技術について調査した
- [ ] 比較表を作成した
- [ ] ユースケース別の推奨を含めた
- [ ] 参照元URL（Sources）を含めた
- [ ] `research/compare/<a>-vs-<b>/REPORT.md` に保存した
- [ ] `research/compare/<a>-vs-<b>/DISCUSSION.md` を作成した
