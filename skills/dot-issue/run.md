# サブコマンド: run

指定されたissueの作業をworktreeで実行し、PR作成まで行う。

## 引数

- `<number>`: 作業するissue番号（必須）

## 手順（MUST実行）

### Step 1: baseブランチの最新化

```bash
git pull origin $(git symbolic-ref --short HEAD)
```

### Step 2: Issue内容確認

```bash
gh issue view <number> --json number,title,body,labels,url
```

### Step 3: 対話的プランニング（AskUserQuestion必須）

**AskUserQuestion ツールを使って**、以下を対話的に確認する：

1. **スコープ確認**: issueの内容から作業範囲を提示し、ユーザーの認識と合っているか確認
2. **実装アプローチ**: 複数のアプローチがある場合は選択肢を提示
3. **影響範囲**: 変更が影響する箇所を確認

```
例: AskUserQuestion で確認すべき内容
- 「このissueの作業範囲は〇〇で合っていますか？」
- 「実装方法として A案 / B案 がありますが、どちらが良いですか？」
- 「関連する〇〇も一緒に修正しますか？」
```

### Step 4: 実装計画の作成

プランニング結果を元に **TodoWrite** で実装計画を作成：
- 具体的な作業ステップをリスト化
- 各ステップの完了条件を明確に

### Step 5: Worktree作成

#### 5.1 ブランチ名の決定

issueのラベルからブランチタイプを判定：

| ラベル | ブランチプレフィックス |
|--------|------------------------|
| `enhancement` | `feat/` |
| `bug` | `fix/` |
| `improvement` | `improve/` |
| `documentation` | `docs/` |
| `refactor` | `refactor/` |
| ラベルなし | `issue/` |

ブランチ名: `<prefix>issue-<number>`（例: `feat/issue-123`）

#### 5.2 Worktree作成コマンド

```bash
# リポジトリ名取得
REPO_NAME=$(basename $(git rev-parse --show-toplevel))
BRANCH_NAME="<prefix>issue-<number>"
WORKTREE_PATH="/tmp/${REPO_NAME}-${BRANCH_NAME}"

# worktree作成（新しいブランチも同時に作成）
git worktree add -b "$BRANCH_NAME" "$WORKTREE_PATH"
```

### Step 6: 作業実行（Taskツール使用）

**Taskツール**を使って、worktree内で実装作業を行う：

```
Task tool の使い方:
- subagent_type: "general-purpose"
- prompt に worktree パスと作業内容を明確に指定
- 例: "以下のworktreeで作業してください: /tmp/repo-feat/issue-123

       作業内容:
       1. xxx を実装
       2. yyy を修正

       完了したらコミットしてください（メッセージに Closes #123 を含める）"
```

**重要:**
- Taskツールに渡すプロンプトにworktreeパスを必ず含める
- コミットメッセージには `Closes #<number>` を含めるよう指示する

### Step 7: PR作成

```bash
cd "$WORKTREE_PATH"

# リモートにプッシュ
git push -u origin "$BRANCH_NAME"

# PR作成（Closes文言はコミットメッセージに含まれているのでbodyには不要）
gh pr create \
  --title "<issueのタイトルを参考に>" \
  --body "## 概要

<変更内容の説明>

## 関連Issue

- #<number>
"
```

### Step 8: Worktree削除

PR作成後、worktreeを自動削除：

```bash
# 元のディレクトリに戻る
cd <元のリポジトリパス>

# worktree削除
git worktree remove "$WORKTREE_PATH"
```

### Step 9: 完了報告

```
## 作業完了

- **Issue**: <issue URL>
- **PR**: <PR URL>
- **ブランチ**: <branch name>

PRがマージされるとissue #<number> が自動クローズされます。
```

## 完了条件

- [ ] baseブランチを最新化した
- [ ] issue内容を確認した
- [ ] AskUserQuestion で対話的にプランニングした
- [ ] TodoWrite で実装計画を作成した
- [ ] worktreeを作成した
- [ ] Taskツールで実装作業を行った
- [ ] `Closes #<number>` を含むコミットを作成した
- [ ] PRを作成した
- [ ] worktreeを削除した
