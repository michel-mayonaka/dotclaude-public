# サブコマンド: list

リポジトリのissue一覧を表示する。

## 手順（MUST実行）

### Step 1: Issue一覧取得

```bash
gh issue list --json number,title,state,url --limit 20
```

### Step 2: 一覧表示

取得したissueを見やすく整形して表示：

```
## Open Issues

| # | タイトル |
|---|----------|
| 123 | <タイトル1> |
| 124 | <タイトル2> |
```

## 完了条件

- [ ] issue一覧を取得した
- [ ] 一覧を表示した
