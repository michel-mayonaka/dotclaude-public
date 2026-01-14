# サブコマンド: run

指定されたissueの作業を実行し、コミット時にクローズする。

## 引数

- `<number>`: 作業するissue番号（必須）

## 手順（MUST実行）

### Step 1: Issue内容確認

```bash
gh issue view <number> --json number,title,body,url
```

### Step 2: 対話的プランニング（AskUserQuestion必須）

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

### Step 3: 実装計画の作成

プランニング結果を元に **TodoWrite** で実装計画を作成：
- 具体的な作業ステップをリスト化
- 各ステップの完了条件を明確に

### Step 4: 作業実行

issueの内容に基づいて作業を実行する。

- 必要に応じてコード変更
- 問題があればユーザーに相談

### Step 5: コミット

作業完了後、コミットメッセージに `Closes #<number>` を含める：

```bash
git add <変更ファイル>
git commit -m "<変更内容の説明>

Closes #<number>"
```

**重要:** `Closes #<number>` をコミットメッセージに含めることで、マージ時にissueが自動クローズされる。

### Step 6: 完了報告

```
## 作業完了

- **Issue**: <issue URL>
- **コミット**: <commit hash>

コミットメッセージに `Closes #<number>` を含めました。
PRマージ時にissueが自動クローズされます。
```

## 完了条件

- [ ] issue内容を確認した
- [ ] AskUserQuestion で対話的にプランニングした
- [ ] TodoWrite で実装計画を作成した
- [ ] 作業を実行した
- [ ] `Closes #<number>` を含むコミットを作成した
