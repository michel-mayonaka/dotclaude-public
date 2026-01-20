# Claude Code カスタマイズ入門

〜 まず /command から始めよう 〜

---

## 1. /command とは

/command は「**よく使うプロンプトを保存しておくショートカット**」。

普段よく使うプロンプトを **/command** の機能を使って名前をつけて登録しておくことができます。
claude起動時に `/` からの自動補完で呼び出せるようになり扱いやすくなるので、まだ活用したことがない方はぜひ活用してみましょう。

### /command でできること

- 長いプロンプトを短縮
- 引数で対象を指定（`/research React hooks`）
- 使えるツールを制限（安全性向上）
- チームで共有（プロジェクトに配置）

### /command でできないこと

- 自動実行（必ず `/command-name` で呼ぶ必要がある）
- 複数ファイルでの構成（1コマンド = 1ファイル）
- 独立したコンテキストでの実行

これらが必要な場合は、別の機能（Skills / Subagents）がある。興味があれば後述の参考リンクへ。

---

## 2. /command を作ってみる

今回は個人用途でも使用しやすい調査用の/command **/research** を試しに作ってみましょう。


### 2.1 ファイルの配置場所

/command は以下のどちらかに `.md` ファイルを置く。

| 場所 | 用途 |
|------|------|
| `~/.claude/commands/` | 個人用（全プロジェクトで使える） |
| `.claude/commands/` | プロジェクト用（チームで共有） |

### 2.2 最小構成で作る

**例: 調査コマンド `/research`**

```bash
# ファイルを作成
mkdir -p ~/.claude/commands
touch ~/.claude/commands/research.md
```

```markdown
# ~/.claude/commands/research.md

$ARGUMENTS について調査してください。

## 調査内容
- 概要と主な特徴
- メリット・デメリット
- 実際の使用例

## 出力形式
- 箇条書きで簡潔に
- 参考URLを含める
```

これだけでコマンドの準備は完了。

### 2.3 実行してみる

1. **Claude Code を起動**
   ```bash
   claude
   ```

2. **`/` を入力してコマンド一覧を表示**
   - 作成した `/research` が一覧に表示される
   - Tab で補完も可能

3. **コマンドを実行**
   ```
   /research React hooks
   ```

4. **結果を確認**
   - Claude が調査を開始し、結果を返してくれる

コマンドが一覧に出ない場合は、ファイルの配置場所とファイル名（`.md` 拡張子）を確認する。

### 2.4 引数を使いこなす

| 変数 | 説明 | 例 |
|------|------|-----|
| `$ARGUMENTS` | 全引数をまとめて取得 | `/research React hooks` → `React hooks` |
| `$1`, `$2`... | 個別に取得 | `/research React hooks` → `$1=React`, `$2=hooks` |

**複数引数の例: 比較コマンド `/compare`**

```markdown
# ~/.claude/commands/compare.md

$1 と $2 を比較してください。

観点:
- パフォーマンス
- 学習コスト
- エコシステム
```

使い方:
```
/compare React Vue
```

### 2.5 オプション設定（応用）

frontmatter で細かい設定も可能。最初は知らなくてOK。

```markdown
---
description: 技術トピックを調査する
allowed-tools: WebSearch, WebFetch, Read, AskUserQuestion
---

$ARGUMENTS について調査してください。
```

| オプション | 説明 |
|-----------|------|
| `description` | `/help` で表示される説明文 |
| `allowed-tools` | 使えるツールを制限 |
| `model` | 使用するモデルを指定 |

### 2.6 おすすめ: AskUserQuestion を活用する

`AskUserQuestion` は Claude がユーザーに質問できるツール。これを `/command` に組み込むと、対話的なワークフローが作れる。

**何が嬉しいか:**

曖昧なプロンプトを投げても、Claude が自動で:
- **スコープを明確化**（どこまで調べる？何を対象にする？）
- **観点を整理**（何を重視する？どんな切り口で？）
- **出力形式を確認**（どんな形でまとめる？）

してくれる。「とりあえず調べて」→「思ってたのと違う...」を防げる。

**例: 要件を確認しながら進める調査コマンド**

```markdown
---
description: 対話的に技術調査を行う
allowed-tools: WebSearch, WebFetch, Read, AskUserQuestion
---

$ARGUMENTS について調査してください。

調査を始める前に、以下を AskUserQuestion で確認してください:
- 調査の目的（導入検討 / 学習 / トラブル解決）
- 重視するポイント（パフォーマンス / 学習コスト / エコシステム）
- 出力形式（箇条書き / 詳細レポート）
```

**ポイント:**

- 権限不要なので安全に使える
- 選択肢形式で聞いてくれるので回答も楽

### 2.7 困ったら Claude に聞く

/command の作成は、Claude と対話しながら進めることもできます。

「こういうコマンドを作りたいんだけど」と相談すれば、雛形を提案してくれます。わからないことがあれば、ファクトチェックしつつ Claude に聞いてみてください。

---

## 3. 社内活用事例

（後日追記予定）

---

## 4. 他にもこんな機能がある

/command に慣れてきたら、他のカスタマイズ機能も試してみよう。

| 機能 | 特徴 | /command との違い |
|------|------|------------------|
| **Skills** | Claude が自動で使ってくれる | 呼ばなくても適用される |
| **Subagents** | 独立したコンテキストで実行 | タスクを完全に分離できる |

興味がある人は以下のドキュメントを参照。

### 参考リンク

- [Slash Commands - 公式ドキュメント](https://docs.anthropic.com/en/docs/claude-code/slash-commands)
- [Agent Skills - 公式ドキュメント](https://docs.anthropic.com/en/docs/claude-code/skills)
- [Create custom subagents - 公式ドキュメント](https://docs.anthropic.com/en/docs/claude-code/sub-agents)
