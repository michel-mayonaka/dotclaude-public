---
prompt: "エージェントブラウザのコメットに自然言語のシナリオでe2eテストやりたいけど、この自然言語のシナリオをどう管理するか検討したい"
date: 2026-01-20 18:30
skill: research/deep-dive
skill_version: v1.2.0
skill_hash: e2bbc82
model: claude-opus-4-5-20251101
tags:
  - ai-tools/browser-automation
  - dev-workflow/e2e-testing
  - claude-code/agent-integration
hearing:
  - question: "エージェントブラウザで自然言語シナリオを管理する際、特に重視したい観点はどれですか？"
    answer: "バージョン管理・差分追跡"
  - question: "想定している利用シーンを教えてください"
    answer: "Claude Codeエージェント連携"
  - question: "自然言語シナリオの粒度感はどの程度を想定していますか？"
    answer: "1行1アクション"
---

# 自然言語E2Eシナリオ管理 詳細調査レポート

## エグゼクティブサマリー

エージェントブラウザ（browser-use、Stagehand等）で自然言語E2Eテストを実施する際、シナリオ管理には **Markdown形式** が現在のベストプラクティスとして台頭している。Playwright Agentsの登場により、「Markdown計画 → コード生成 → 自動修復」のワークフローが確立され、Claude Codeとの親和性も高い。1行1アクションの粒度であれば、Git diffで変更追跡が容易になり、レビュープロセスも効率化できる。

---

## 1. 基本概念

### 1.1 定義と背景

**自然言語E2Eテスト** とは、従来のコードベースのセレクタ指定ではなく、人間が読める自然言語でテストシナリオを記述し、AIがそれを解釈・実行するアプローチである。

歴史的背景:
- **2010年代**: Cucumber/Gherkinが「ビジネスリーダブル」なテスト記述として登場
- **2023年**: LLMの発達により、より自由な自然言語での記述が可能に
- **2025年**: Playwright Agents、browser-use、Stagehandなど専用フレームワークが成熟

### 1.2 解決する問題

| 従来の課題 | 自然言語アプローチによる解決 |
|-----------|---------------------------|
| セレクタの脆弱性 | AIがセマンティックに要素を特定 |
| メンテナンスコスト | 自己修復（Self-healing）機能 |
| 非エンジニアの参加障壁 | 平易な言葉でシナリオ記述可能 |
| 仕様書との乖離 | シナリオ自体がドキュメント化 |

### 1.3 主要な構成要素

```
┌─────────────────────────────────────────────────────────┐
│                    シナリオ管理層                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │ Markdown    │  │ YAML/JSON   │  │ Gherkin     │     │
│  │ テスト計画   │  │ 設定ファイル │  │ Feature     │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│                    実行エンジン層                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │ Playwright  │  │ Stagehand   │  │ browser-use │     │
│  │ Agents      │  │             │  │             │     │
│  └─────────────┘  └─────────────┘  └─────────────┘     │
└─────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────┐
│                    ブラウザ操作層                        │
│  ┌─────────────┐  ┌─────────────┐                      │
│  │ Playwright  │  │ Puppeteer   │                      │
│  │ Core        │  │             │                      │
│  └─────────────┘  └─────────────┘                      │
└─────────────────────────────────────────────────────────┘
```

---

## 2. アーキテクチャ / 仕組み

### 2.1 全体構造

Claude Codeエージェント連携を想定した推奨アーキテクチャ:

```
project-root/
├── .claude/
│   └── commands/
│       └── e2e-test.md          # Claude Code用カスタムコマンド
├── e2e/
│   ├── plans/                   # テスト計画（Markdown）
│   │   ├── auth/
│   │   │   ├── login.md
│   │   │   └── logout.md
│   │   └── checkout/
│   │       └── purchase-flow.md
│   ├── specs/                   # 生成されたテストコード
│   │   └── *.spec.ts
│   ├── fixtures/                # テストデータ
│   │   └── users.json
│   └── config/
│       └── e2e.config.ts
└── package.json
```

### 2.2 主要コンポーネント

#### Playwright Agents（推奨）

Playwrightが公式提供する3つの専門エージェント:

| エージェント | 役割 | 入力 | 出力 |
|-------------|------|------|------|
| **Planner** | シナリオ設計 | 自然言語の要件 | Markdownテスト計画 |
| **Generator** | コード生成 | Markdownテスト計画 | `.spec.ts`ファイル |
| **Healer** | 自動修復 | 失敗したテスト | 修正パッチ |

#### Stagehand

browser-useの代替として、より低レベルな制御が可能:

- `act()`: 単一アクション実行（1行1アクション向け）
- `agent.execute()`: 複数ステップの連続実行
- `extract()`: 構造化データ抽出（Zod/Pydanticスキーマ）

### 2.3 データフロー / 処理フロー

**Claude Code連携フロー**:

```
┌───────────────────────────────────────────────────────────┐
│ 1. シナリオ作成                                            │
│    ユーザー → 自然言語で要件を記述                          │
│    または Claude Code → シナリオを自動生成                  │
└───────────────────────────────────────────────────────────┘
                            ↓
┌───────────────────────────────────────────────────────────┐
│ 2. Markdownテスト計画への変換                              │
│    Planner Agent が構造化されたMarkdownを生成              │
│    → e2e/plans/<feature>/<scenario>.md                    │
└───────────────────────────────────────────────────────────┘
                            ↓
┌───────────────────────────────────────────────────────────┐
│ 3. Git管理                                                 │
│    - PR作成 → レビュー → マージ                            │
│    - diff で変更箇所を明確化                               │
└───────────────────────────────────────────────────────────┘
                            ↓
┌───────────────────────────────────────────────────────────┐
│ 4. テストコード生成                                        │
│    Generator Agent が .spec.ts を生成                      │
│    → e2e/specs/<scenario>.spec.ts                         │
└───────────────────────────────────────────────────────────┘
                            ↓
┌───────────────────────────────────────────────────────────┐
│ 5. 実行 & 修復                                             │
│    CI/CD で実行 → 失敗時は Healer Agent が修正             │
└───────────────────────────────────────────────────────────┘
```

---

## 3. 技術的詳細

### 3.1 シナリオファイル形式の比較

| 形式 | Git diff適性 | 可読性 | AIパース性 | 推奨度 |
|------|-------------|--------|-----------|--------|
| **Markdown** | ◎ 優秀 | ◎ 優秀 | ◎ 優秀 | ⭐ 推奨 |
| YAML | ○ 良好 | ○ 良好 | ○ 良好 | 設定用途向け |
| Gherkin | △ 中程度 | ○ 良好 | △ 中程度 | レガシー互換時 |
| JSON | × 困難 | △ 中程度 | ◎ 優秀 | データ用途向け |

### 3.2 推奨Markdownフォーマット（1行1アクション）

```markdown
---
feature: ユーザー認証
scenario: 新規ユーザーがログインする
priority: high
tags: [auth, critical-path]
---

# ユーザーログインシナリオ

## 前提条件
- テスト用ユーザーが存在する（email: test@example.com）
- ユーザーはログアウト状態である

## ステップ

### 1. ログインページへのアクセス
1. トップページを開く
2. 「ログイン」リンクをクリックする
3. ログインフォームが表示されることを確認する

### 2. 認証情報の入力
4. メールアドレス欄に「test@example.com」を入力する
5. パスワード欄に「password123」を入力する
6. 「ログイン」ボタンをクリックする

### 3. ログイン後の確認
7. ダッシュボードページにリダイレクトされることを確認する
8. ヘッダーに「ようこそ」メッセージが表示されることを確認する
9. ログアウトボタンが表示されることを確認する

## 期待結果
- ユーザーがダッシュボードにアクセスできる
- セッションが正しく開始される
```

### 3.3 Git差分追跡に最適化した設計原則

**1行1アクションの利点**:

```diff
 ### 2. 認証情報の入力
 4. メールアドレス欄に「test@example.com」を入力する
-5. パスワード欄に「password123」を入力する
+5. パスワード欄に「securePass456!」を入力する
 6. 「ログイン」ボタンをクリックする
```

- 変更箇所が1行で明確
- レビュー時に何が変わったか即座に把握可能
- revert も容易

**ディレクトリ構造のベストプラクティス**:

```
e2e/plans/
├── _shared/                     # 共通ステップ（ログイン前提等）
│   └── auth-setup.md
├── auth/
│   ├── login.md
│   ├── logout.md
│   └── password-reset.md
├── checkout/
│   ├── add-to-cart.md
│   └── purchase.md
└── README.md                    # シナリオ一覧・命名規則
```

---

## 4. 実践ガイド

### 4.1 導入方法（Playwright Agents + Claude Code）

```bash
# Playwright Agentsの初期化
npx playwright init-agents --loop=claude

# 必要な依存関係
npm install @playwright/test
```

### 4.2 Claude Codeカスタムコマンドの設定

`.claude/commands/e2e-plan.md`:

```markdown
# E2Eテスト計画作成

指定された機能についてE2Eテスト計画を作成します。

## 使用方法
/e2e-plan <機能名> [オプション]

## 実行内容
1. e2e/plans/<機能名>/ ディレクトリを作成
2. Markdown形式でテスト計画を生成
3. 1行1アクションの粒度で記述

## フォーマット
- front-matter: feature, scenario, priority, tags
- セクション: 前提条件, ステップ, 期待結果
- 番号付きリストでアクションを記述
```

### 4.3 高度な使い方：シナリオの組み合わせ

`e2e/plans/checkout/full-purchase.md`:

```markdown
---
feature: 購入フロー
scenario: ゲストユーザーが商品を購入する
includes:
  - ../_shared/guest-setup.md
  - add-to-cart.md
priority: critical
---

# 完全購入フローシナリオ

## インクルードシナリオ
このシナリオは以下のシナリオを前提として実行されます:
- ゲストセットアップ（_shared/guest-setup.md）
- カート追加（add-to-cart.md）

## 追加ステップ

### 4. 決済情報の入力
10. 「決済に進む」ボタンをクリックする
11. クレジットカード番号欄に「4242424242424242」を入力する
...
```

### 4.4 ベストプラクティス

1. **命名規則の統一**
   - ファイル名: kebab-case（`user-login.md`）
   - シナリオ名: 日本語で明確に（「新規ユーザーがログインする」）

2. **タグによる分類**
   ```yaml
   tags: [auth, critical-path, smoke-test]
   ```

3. **変更履歴のコミットメッセージ**
   ```
   test(e2e): ログインシナリオにMFA検証ステップを追加

   - ステップ7-9を追加: MFAコード入力フロー
   - 期待結果を更新: MFA成功後のリダイレクト確認
   ```

4. **PRテンプレートの活用**
   ```markdown
   ## E2Eシナリオ変更

   ### 変更内容
   - [ ] 新規シナリオ追加
   - [ ] 既存シナリオ修正
   - [ ] シナリオ削除

   ### 影響範囲
   - 対象機能:
   - 関連シナリオ:

   ### テスト実行結果
   - [ ] ローカルで実行確認済み
   ```

---

## 5. パターンとアンチパターン

### 5.1 推奨パターン

#### パターン1: Atomic Scenario（原子的シナリオ）

**状況**: 単一の機能・ユースケースをテストする場合

**実装**:
```markdown
# ログインシナリオ
## ステップ
1. ログインページを開く
2. メールアドレスを入力する
3. パスワードを入力する
4. ログインボタンをクリックする
5. ダッシュボードが表示されることを確認する
```

**利点**:
- 失敗時の原因特定が容易
- 他のシナリオと組み合わせやすい
- diff がクリーン

#### パターン2: Shared Prerequisites（共有前提条件）

**状況**: 複数シナリオで同じセットアップが必要な場合

**実装**:
```
e2e/plans/
├── _shared/
│   ├── logged-in-user.md      # ログイン済み状態
│   └── cart-with-item.md      # カートに商品あり状態
```

**利点**:
- DRY原則の遵守
- メンテナンス箇所の集約

#### パターン3: Parameterized Steps（パラメータ化ステップ）

**状況**: 同じフローを異なるデータで実行する場合

**実装**:
```markdown
## ステップ
1. 検索欄に「${searchTerm}」を入力する
2. 検索ボタンをクリックする
3. 「${expectedResult}」が表示されることを確認する

## テストデータ
| searchTerm | expectedResult |
|------------|----------------|
| iPhone | iPhone 15 Pro |
| Galaxy | Samsung Galaxy |
```

### 5.2 アンチパターン

#### アンチパターン1: Mega Scenario（巨大シナリオ）

**問題**: 1つのシナリオに100ステップ以上を詰め込む

**代替案**: 機能単位で分割し、`includes` で組み合わせる

#### アンチパターン2: Hardcoded Selectors（ハードコードセレクタ）

**問題**:
```markdown
# 悪い例
1. `#login-btn-v2-new` をクリックする
```

**代替案**:
```markdown
# 良い例
1. 「ログイン」ボタンをクリックする
```

#### アンチパターン3: Implicit Assertions（暗黙のアサーション）

**問題**:
```markdown
1. ログインする
2. 商品を購入する  # 成功したかどうか不明
```

**代替案**:
```markdown
1. ログインする
2. ダッシュボードが表示されることを確認する
3. 商品を購入する
4. 「注文完了」メッセージが表示されることを確認する
```

---

## 6. パフォーマンスと最適化

### 6.1 パフォーマンス特性

| 要素 | 影響 | 最適化方法 |
|------|------|-----------|
| LLM推論 | 各ステップで発生 | バッチ処理、キャッシュ |
| ブラウザ起動 | 数秒のオーバーヘッド | ブラウザプール |
| スクリーンショット | ディスクI/O | 失敗時のみ取得 |
| シナリオ数 | 線形増加 | 並列実行 |

### 6.2 最適化テクニック

1. **シナリオの並列実行**
   ```typescript
   // playwright.config.ts
   export default defineConfig({
     workers: 4,
     fullyParallel: true,
   });
   ```

2. **共有セットアップの再利用**
   ```typescript
   // ログイン状態をストレージとして保存
   test.use({ storageState: 'auth.json' });
   ```

3. **スマートリトライ**
   - Healer Agentによる自動修復
   - flaky test の検出と対処

### 6.3 スケーラビリティ

- **小規模**（〜50シナリオ）: 単一リポジトリ、手動実行
- **中規模**（50-200シナリオ）: タグベースの選択実行、CI統合
- **大規模**（200+シナリオ）: シャーディング、分散実行、専用インフラ

---

## 7. 制限事項と注意点

### 7.1 既知の制限

| 制限 | 説明 | 回避策 |
|------|------|--------|
| LLM依存 | モデルの解釈精度に依存 | 明確な記述、定期的な検証 |
| 非決定性 | 同じシナリオでも実行結果が異なる可能性 | リトライ設定、アサーション強化 |
| 複雑なUI | ドラッグ&ドロップ等は難しい | 低レベルAPI併用 |
| コスト | LLM APIコールが発生 | ローカルモデル検討 |

### 7.2 よくある問題と解決策

| 問題 | 原因 | 解決策 |
|------|------|--------|
| 要素が見つからない | セレクタ変更 | Healer Agentで自動修復 |
| タイムアウト | 読み込み遅延 | 明示的な待機条件を記述 |
| 認証エラー | セッション切れ | セットアップシナリオの見直し |
| diff が大きすぎる | 一括変更 | 原子的コミットに分割 |

### 7.3 セキュリティ考慮事項

1. **認証情報の管理**
   - シナリオに直接パスワードを書かない
   - 環境変数または secrets manager を使用
   ```markdown
   5. パスワード欄に「${TEST_USER_PASSWORD}」を入力する
   ```

2. **テストデータの分離**
   - 本番データを使用しない
   - テスト専用環境を用意

3. **シナリオファイルのアクセス制御**
   - センシティブな情報を含む場合は暗号化

---

## 8. エコシステムと関連技術

### 8.1 関連ツール・ライブラリ

| ツール | 説明 | URL |
|--------|------|-----|
| Playwright Agents | 公式AI統合エージェント | [playwright.dev](https://playwright.dev) |
| Stagehand | AI browser automation framework | [stagehand.dev](https://www.stagehand.dev/) |
| browser-use | Python/Node.js向けAIブラウザ操作 | [GitHub](https://github.com/browser-use/browser-use) |
| Virtuoso QA | ノーコードNL E2Eプラットフォーム | [virtuosoqa.com](https://www.virtuosoqa.com/) |
| PretzelDuck | Playwright用NL拡張 | [GitHub](https://github.com/ryanhaticus/pretzelduck) |

### 8.2 代替技術との比較

| アプローチ | Git diff適性 | AI連携 | 学習コスト | 適用シーン |
|-----------|-------------|--------|-----------|-----------|
| **Markdown + Playwright Agents** | ◎ | ◎ | 低 | Claude Code連携 |
| Gherkin/Cucumber | ○ | △ | 中 | BDD重視チーム |
| Virtuoso QA（SaaS） | × | ◎ | 低 | ノーコード志向 |
| 純粋Playwright | ○ | × | 高 | 高度なカスタマイズ |

### 8.3 Claude Code統合

**推奨連携パターン**:

```
┌─────────────────────────────────────────┐
│         Claude Code Session             │
├─────────────────────────────────────────┤
│ 1. /e2e-plan <feature>                  │
│    → Markdown計画を生成                 │
│                                         │
│ 2. レビュー & 修正                       │
│    → Git commit                         │
│                                         │
│ 3. Generator Agent呼び出し              │
│    → .spec.ts 生成                      │
│                                         │
│ 4. テスト実行                           │
│    → 結果をフィードバック               │
│                                         │
│ 5. 失敗時: Healer Agent                 │
│    → 自動修復                           │
└─────────────────────────────────────────┘
```

---

## 9. 今後の展望

### 9.1 ロードマップ

- **2025 Q1-Q2**: Playwright Agents GA、Stagehand v4
- **2025後半**: ローカルLLM対応の拡充（コスト削減）
- **2026以降**: マルチモーダル（音声・動画）シナリオのサポート

### 9.2 コミュニティ動向

- **GitHub Discussions**: Playwright MCP、browser-use の活発な議論
- **Hacker News**: AIテスト自動化への関心増加
- **企業採用**: Shopify、Vercel等が先行導入

---

## 10. まとめと推奨事項

### 10.1 総評

自然言語E2Eシナリオ管理は、**Markdown形式 + Playwright Agents + Git** の組み合わせが現時点での最適解である。特に以下の条件で効果的:

- 1行1アクションの粒度でdiff追跡が重要
- Claude Code等のAIエージェントとの連携を想定
- 非エンジニアもシナリオレビューに参加する

### 10.2 推奨される使用シーン

1. **Claude Codeでのテスト駆動開発**
   - 機能実装前にシナリオを記述
   - AIがテストコードを生成
   - 失敗→修正→成功のループ

2. **レガシーシステムのE2E導入**
   - 既存UIをAIが探索
   - シナリオを自動生成
   - 段階的にカバレッジ拡大

3. **QAチームとの協業**
   - QAがMarkdownでシナリオ作成
   - エンジニアがレビュー
   - 自動でテストコード生成

### 10.3 次のステップ

1. **即座に実行可能**
   ```bash
   npx playwright init-agents --loop=claude
   ```

2. **PoC（概念実証）の推奨範囲**
   - 1-2の重要フローを選定
   - Markdownシナリオを作成
   - 生成→実行→修復のサイクルを検証

3. **チーム導入時の検討事項**
   - 命名規則・ディレクトリ構造の合意
   - PRレビュープロセスの定義
   - CI/CD統合計画

---

## 参考リソース

### 公式リソース

- [Playwright Agents Documentation](https://playwright.dev/)
- [Stagehand Official Site](https://www.stagehand.dev/)
- [Claude Code Documentation](https://docs.anthropic.com/en/docs/claude-code)

### 学習リソース

- [Write automated tests with Claude Code using Playwright Agents](https://shipyard.build/blog/playwright-agents-claude-code/)
- [Understanding the Playwright Generator Agent](https://shipyard.build/blog/playwright-test-generator-agent/)
- [E2E Testing with Claude Code](https://shipyard.build/blog/e2e-testing-claude-code/)

### コミュニティ

- [Playwright GitHub Discussions](https://github.com/microsoft/playwright/discussions)
- [browser-use GitHub](https://github.com/browser-use/browser-use)

---

## Sources

- [Best Practices for End-to-End Testing in 2025](https://www.bunnyshell.com/blog/best-practices-for-end-to-end-testing-in-2025/)
- [Natural Language End-to-End Testing: Write E2E Tests in Plain English](https://www.virtuosoqa.com/post/natural-language-end-to-end-testing-plain-english)
- [Stagehand: The AI Browser Automation Framework](https://github.com/browserbase/stagehand)
- [Stagehand v3: The Fastest AI-Ready Automation Framework](https://www.browserbase.com/blog/stagehand-v3)
- [Why Use Gherkin for Automated Test Scripts in 2026?](https://testquality.com/why-use-gherkin-for-automated-test-scripts-in-2026/)
- [Cucumber Testing: A Key to Generative AI in Test Automation](https://kobiton.com/blog/cucumber-testing-a-key-to-generative-ai-in-test-automation/)
- [E2E Testing with Claude Code](https://shipyard.build/blog/e2e-testing-claude-code/)
- [Write automated tests with Claude Code using Playwright Agents](https://shipyard.build/blog/playwright-agents-claude-code/)
- [Understanding the Playwright Generator Agent](https://shipyard.build/blog/playwright-test-generator-agent/)
- [Playwright Test Agents: Setup, Components, and Limitations](https://www.browserstack.com/guide/playwright-agent)
- [Execute E2E Test Cases Using Natural Language with Intelli-Browser](https://dev.to/chlorine/execute-e2e-test-cases-using-natural-language-with-intelli-browser-1d1f)
- [Version Control Best Practices](https://about.gitlab.com/topics/version-control/version-control-best-practices/)
- [How to Use Version Control for Documentation](https://blog.pixelfreestudio.com/how-to-use-version-control-for-documentation/)
