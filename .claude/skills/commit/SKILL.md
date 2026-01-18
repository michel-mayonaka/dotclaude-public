---
name: commit
description: dotclaudeリポジトリ専用のコミットコマンド。整合性チェックを行い、コミット＋pushまでを実行する。
user-invocable: true
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
  - AskUserQuestion
---

# /commit

dotclaudeリポジトリ専用のコミットコマンド。
整合性チェックを行い、コミット＋pushまでを実行する。

## 手順

### Step 1: 変更内容の確認

```bash
git status
git diff --cached
git diff
```

### Step 2: 整合性チェック

以下の観点でチェックを実行：

#### 2.1 命名規則の整合性

変更されたファイルが命名規則に従っているか確認：

| 種類 | 規則 |
|------|------|
| commands | `dot-<name>.md` |
| skills | `dot-<name>/SKILL.md` |
| agents | `dot-<name>.md` |

**チェック方法:**
- `commands/` 配下: `dot-` prefixがあるか
- `skills/` 配下: ディレクトリ名が `dot-` で始まり、`SKILL.md` が存在するか
- `agents/` 配下: `dot-` prefixがあるか

#### 2.2 ドキュメントの更新漏れ

以下をチェック：

- `commands/`、`skills/`、`agents/` に新規追加があった場合、`CLAUDE.md` の更新が必要か検討
- 既存のスキル/コマンドの機能変更があった場合、関連ドキュメントが更新されているか

#### 2.3 プロンプト内の参照整合性

変更されたMarkdownファイル内の参照をチェック：

- `[text](./path)` 形式のリンクが有効か
- 参照されているファイルが存在するか

### Step 3: チェック結果の報告

```
## 整合性チェック結果

### 命名規則
- [ ] OK / [ ] NG: <詳細>

### ドキュメント更新
- [ ] OK / [ ] 要確認: <詳細>

### 参照整合性
- [ ] OK / [ ] NG: <詳細>
```

**NGがある場合**: ユーザーに修正を提案し、確認を取る。

### Step 4: コミット

チェックがOKの場合、コミットを実行：

1. 変更内容を分析してコミットメッセージを生成
2. ユーザーにコミットメッセージを確認

```bash
git add <変更ファイル>
git commit -m "<生成したコミットメッセージ>"
```

### Step 5: Push

```bash
git push origin <current-branch>
```

### Step 6: 完了報告

```
## コミット完了

- **コミット**: <commit hash>
- **ブランチ**: <branch name>
- **Push**: 完了

整合性チェック: すべてOK
```

## 注意事項

- 整合性チェックでNGがあった場合は、修正後に再度 `/commit` を実行
- pushに失敗した場合はエラー内容を報告し、ユーザーに対応を確認
