---
prompt: "webブラウザのe2eテストを自然言語シナリオで行うにはどういう手段がよいか調査して"
date: 2026-01-20 20:30
skill: research/deep-dive
skill_version: v1.2.0
skill_hash: e2bbc82
model: claude-opus-4-5-20251101
tags:
  - ai-tools/browser-automation
  - dev-workflow/e2e-testing
  - dev-workflow/qa-automation
hearing:
  - question: "既存レポート（natural-language-e2e-scenario-management）があります。今回の調査で特に知りたい側面はどれですか？"
    answer: "1と3（ツール比較重視、最新動向）で。あとa11y考慮せずに要素特定できるかは知りたい"
  - question: "想定しているユースケースを教えてください"
    answer: "全部（Comet連携、Claude Code連携、CI/CD統合、手動QA支援）"
---

# 自然言語E2Eテストツール 詳細調査レポート

## エグゼクティブサマリー

2025-2026年の自然言語E2Eテストツールは、**要素特定方式**によって大きく3つのアプローチに分類される。（1）アクセシビリティツリー方式（Playwright MCP、Stagehand v3）、（2）ハイブリッドDOM+Vision方式（browser-use）、（3）純粋Vision方式（Skyvern）。a11y属性なしでの要素特定は、**Vision方式**が最も堅牢だが速度・コストのトレードオフがある。ユースケース（Comet連携、Claude Code連携、CI/CD、QA支援）ごとに最適なツール選択が異なり、本レポートでは各ツールの技術詳細と選定基準を提示する。

---

## 1. 基本概念

### 1.1 定義と背景

**自然言語E2Eテスト** とは、従来のコードベースのセレクタ指定ではなく、人間が読める自然言語でテストシナリオを記述し、AIがそれを解釈・実行するアプローチである。

**2025-2026年の転換点**:
- **2025年3月**: Microsoft が Playwright MCP をリリース、MCP が標準プロトコルとして台頭
- **2025年後半**: Stagehand v3 が Playwright 依存を解消、CDP直接制御へ移行
- **2026年**: MCP が AI 開発環境統合のデファクトスタンダードに

### 1.2 解決する問題

| 従来の課題 | 自然言語アプローチによる解決 |
|-----------|---------------------------|
| セレクタの脆弱性（XPath/CSS） | AI がセマンティック・視覚的に要素を特定 |
| レイアウト変更による破損 | 自己修復（Self-healing）機能 |
| メンテナンスコスト | 人間可読シナリオで保守性向上 |
| a11y 属性依存 | Vision 方式で属性なしでも特定可能 |

### 1.3 要素特定の3つのアプローチ

```
┌─────────────────────────────────────────────────────────────┐
│              要素特定アプローチの分類                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────┐   ┌─────────────────┐                 │
│  │ Accessibility   │   │ Hybrid          │                 │
│  │ Tree 方式       │   │ DOM + Vision    │                 │
│  │                 │   │                 │                 │
│  │ • Playwright MCP│   │ • browser-use   │                 │
│  │ • Stagehand v3  │   │ • Comet (部分)  │                 │
│  │ • Comet         │   │                 │                 │
│  └─────────────────┘   └─────────────────┘                 │
│                                                             │
│  ┌─────────────────┐                                        │
│  │ Pure Vision     │                                        │
│  │ 方式            │                                        │
│  │                 │                                        │
│  │ • Skyvern       │                                        │
│  │ • OmniParser    │                                        │
│  └─────────────────┘                                        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. ツール詳細比較

### 2.1 主要ツール一覧

| ツール | 言語 | 要素特定方式 | a11y属性なし対応 | 速度 | 精度 |
|--------|------|-------------|-----------------|------|------|
| **Stagehand v3** | TypeScript | A11y Tree + Cache | △ 限定的 | ◎ 最速 | ○ 高 |
| **browser-use** | Python | Hybrid (DOM+Vision) | ○ 良好 | ○ 中 | ◎ 最高 |
| **Skyvern** | Python | Pure Vision | ◎ 優秀 | △ 低速 | ○ 高 |
| **Playwright MCP** | Multi | A11y Tree | × 依存 | ◎ 最速 | ○ 高 |
| **Comet** | N/A (SaaS) | A11y Tree + DOM | △ 限定的 | ◎ 高速 | ○ 高 |

### 2.2 Stagehand v3

**概要**: Browserbase が提供する AI ブラウザ自動化フレームワーク。v3 で Playwright 依存を解消し、CDP 直接制御に移行。

**内部アーキテクチャ**:

```
┌─────────────────────────────────────────────────────────────┐
│                    Stagehand v3 Architecture                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │   act()     │  │  extract()  │  │  observe()  │        │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘        │
│         │                │                │                │
│         ▼                ▼                ▼                │
│  ┌─────────────────────────────────────────────────┐       │
│  │          Accessibility Tree (A11Y)              │       │
│  │    Chrome DevTools Protocol 直接アクセス         │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                 │
│                          ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │           Multi-Model LLM Router                │       │
│  │  • Claude: 高レベル推論・計画                     │       │
│  │  • GPT-4o: ブラウザアクション実行                 │       │
│  │  • Gemini: 観察タスク（コスト効率）              │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                 │
│                          ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │            Action Cache System                  │       │
│  │    セレクタ破損時に自動で AI 再クエリ            │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**コア API**:

```typescript
// act(): 自然言語でアクション実行
await page.act("click the sign in button");

// extract(): データ抽出（Zodスキーマ対応）
const data = await page.extract("the price of the first item");

// observe(): 要素探索・アクションプレビュー
const actions = await page.observe("find all interactive elements");
```

**a11y属性なしでの動作**:
- Accessibility Tree に依存するため、a11y 属性がない要素は認識しにくい
- **Hybrid Mode**（`experimental: true`）で座標ベースクリックが可能
- キャッシュ破損時の自動修復機能で部分的にカバー

### 2.3 browser-use

**概要**: Python ベースのオープンソース AI ブラウザ自動化ライブラリ。DOM と Vision のハイブリッドアプローチで高精度。

**ハイブリッド DOM + Vision アプローチ**:

```
┌─────────────────────────────────────────────────────────────┐
│                 browser-use Automation Loop                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  User Input: "Find the top 5 articles on Hacker News"       │
│                          │                                  │
│                          ▼                                  │
│  ┌─────────────────────────────────────────────────┐       │
│  │           LLM Processing                        │       │
│  │     タスクと現在のページ状態を受信              │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                  │
│                          ▼                                  │
│  ┌─────────────────────────────────────────────────┐       │
│  │         DOM + Vision Analysis                   │       │
│  │  • DOM: ページコードを抽出                       │       │
│  │  • Vision: スクリーンショットを撮影・分析        │       │
│  │  → LLM が両方を解析して画面を理解               │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                  │
│                          ▼                                  │
│  ┌─────────────────────────────────────────────────┐       │
│  │          Action Planning                        │       │
│  │     次のアクションを決定                        │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                  │
│                          ▼                                  │
│  ┌─────────────────────────────────────────────────┐       │
│  │       Playwright Execution                      │       │
│  │     ブラウザエンジンがアクション実行             │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**使用例**:

```python
from browser_use import Agent
from langchain_openai import ChatOpenAI

agent = Agent(
    task="Go to wikipedia and type 'AI automation' into search",
    llm=ChatOpenAI(model="gpt-4o"),
    use_vision=True  # Vision 有効化で a11y 属性なし要素も認識
)

result = await agent.run()
```

**a11y属性なしでの動作**:
- **`use_vision=True`** で視覚認識を有効化
- DOM に明確なラベルがない要素でも視覚的に特定可能
- WebVoyager ベンチマーク: **89.1%** 達成

### 2.4 Skyvern

**概要**: 純粋 Vision LLM ベースのブラウザ自動化。XPath/CSS セレクタに一切依存しない。

**視覚認識アーキテクチャ**:

```
┌─────────────────────────────────────────────────────────────┐
│                   Skyvern Multi-Agent System                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │  Planner    │  │   Actor     │  │  Validator  │        │
│  │  Agent      │  │   Agent     │  │   Agent     │        │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘        │
│         │                │                │                │
│         └────────────────┼────────────────┘                │
│                          │                                 │
│                          ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │         Computer Vision Engine                  │       │
│  │  • スクリーンショット処理                        │       │
│  │  • ボタン/フォーム/リンクを視覚パターンから識別  │       │
│  │  • HTML 属性ではなく視覚特性で認識              │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                 │
│                          ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │         Semantic Reasoning                      │       │
│  │  コンテキストと機能目的から要素の意味を理解      │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**a11y属性なしでの動作**:
- **完全に視覚ベース**: HTML 属性に一切依存しない
- 未知の Web サイトでも動作可能
- レイアウト変更に強い（XPath 破損の概念がない）
- WebVoyager ベンチマーク: **85.8%** 達成

**制限事項**:
- LLM API コールが多く、コスト・速度面で不利
- 複雑な UI（Canvas、WebGL）は苦手

### 2.5 Playwright MCP

**概要**: Microsoft が提供する MCP サーバー。LLM が Accessibility Tree を通じてブラウザを操作。

**Snapshot Mode vs Vision Mode**:

| 項目 | Snapshot Mode (デフォルト) | Vision Mode |
|------|---------------------------|-------------|
| データソース | Accessibility Tree | スクリーンショット |
| 速度 | ◎ 高速 | △ 低速 |
| 信頼性 | ◎ 高い（構造化データ） | △ 解釈誤差あり |
| リソース | Vision モデル不要 | Vision モデル必須 |
| a11y 属性なし | × 困難 | ○ 可能 |

**Accessibility Tree の仕組み**:

```json
// Snapshot Mode が LLM に提供するデータ
{
  "role": "textbox",
  "name": "Username or email address"
},
{
  "role": "button",
  "name": "Sign in"
}
```

**a11y属性なしでの動作**:
- **Snapshot Mode**: a11y 属性に強く依存、属性なしでは認識困難
- **Vision Mode**: フォールバックとして使用可能だが非推奨
- Canvas 要素など A11y Tree にない要素は Vision Mode で対応

### 2.6 Comet (Perplexity)

**概要**: Perplexity が提供する AI エージェントブラウザ。自然言語でタスク自動化。

**要素特定の仕組み**:

```
┌─────────────────────────────────────────────────────────────┐
│                    Comet Element Detection                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │         Accessibility Tree                      │       │
│  │  • roles, ARIA attributes, labels, states       │       │
│  └─────────────────────────────────────────────────┘       │
│                          +                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │              Raw DOM                            │       │
│  │  • 完全な構造、属性、コンテンツにアクセス        │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                 │
│       ※ スクリーンショットは使用しない                     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**大規模 DOM の処理**:

| 処理方法 | 内容 |
|----------|------|
| Filtering | 可視・インタラクティブ要素のみ抽出 |
| Pruning | スクリプト・スタイル・隠し要素を除外 |
| Summarization | 階層構造をフラット化・ロール別グループ化 |
| Chunking | DOM を論理的セクションに分割 |

**a11y属性なしでの動作**:
- **スクリーンショット非使用**のため、視覚的認識は不可
- `<button>` タグなしのクリック可能画像は認識失敗の可能性
- ラベルなし画像/SVG は「reliably identify or act on it」困難

**制限事項**:
- クロスオリジン iframe は操作不可
- 非標準実装（`<div onclick>`等）は認識失敗リスク
- 単純タスクで約 85% の成功率

---

## 3. a11y 属性なしでの要素特定

### 3.1 技術アプローチ比較

| アプローチ | 原理 | a11y属性なし対応 | 速度 | コスト |
|-----------|------|-----------------|------|--------|
| **Accessibility Tree** | ブラウザの A11y API を使用 | × 依存 | ◎ | 低 |
| **DOM + 視覚** | DOM 解析 + スクリーンショット | ○ 良好 | ○ | 中 |
| **純粋 Vision** | スクリーンショットのみ | ◎ 優秀 | △ | 高 |

### 3.2 各ツールの a11y 属性依存度

```
a11y 属性依存度（低い方が属性なしでも動作）

Skyvern      ████░░░░░░░░░░░░░░░░  依存度: 低（Vision ベース）
browser-use  ██████████░░░░░░░░░░  依存度: 中（Hybrid）
Stagehand    ████████████████░░░░  依存度: 高（A11y Tree）
Comet        ████████████████░░░░  依存度: 高（A11y Tree）
Playwright   ██████████████████░░  依存度: 最高（A11y Tree）
```

### 3.3 a11y 属性がない場合の推奨戦略

**1. Vision 有効化（browser-use）**:

```python
agent = Agent(
    task="Click the submit button",
    llm=ChatOpenAI(model="gpt-4o"),
    use_vision=True  # 視覚認識で属性なし要素も特定
)
```

**2. Hybrid Mode（Stagehand）**:

```typescript
const stagehand = new Stagehand({
  experimental: true  // 座標ベースアクション有効化
});
```

**3. 純粋 Vision（Skyvern）**:
- XPath/CSS に一切依存しないため、属性の有無は関係なし
- コスト・速度のトレードオフを許容できる場合に推奨

---

## 4. ユースケース別推奨

### 4.1 Comet 連携

| 要件 | 推奨ツール | 理由 |
|------|-----------|------|
| Comet 内でのテスト | Comet 内蔵機能 | A11y Tree + DOM 解析で高速 |
| Comet + 外部連携 | browser-use | Python ベースで統合しやすい |
| a11y 属性なしサイト | Skyvern | Vision ベースで確実 |

**Comet の制限を補完する方法**:
- Comet はスクリーンショット非使用のため、非標準 UI では失敗リスク
- **Harness AI Test** のような DOM + Screenshot ハイブリッドツールで補完

### 4.2 Claude Code 連携

| 要件 | 推奨ツール | 理由 |
|------|-----------|------|
| 高速テスト生成 | Stagehand + Playwright | TypeScript 親和性、キャッシュ機能 |
| 自然言語シナリオ | Playwright MCP | MCP 経由で Claude が直接操作 |
| 複雑な UI | browser-use | Vision 有効化で堅牢 |

**推奨アーキテクチャ**:

```
┌─────────────────────────────────────────────────────────────┐
│                  Claude Code + E2E Testing                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Claude Code                                               │
│       │                                                    │
│       ├─── Playwright MCP ─────→ ブラウザ（Snapshot Mode） │
│       │                                                    │
│       └─── Stagehand Agent ───→ ブラウザ（A11y Tree）     │
│                                                            │
│  ※ a11y 属性なしの場合: browser-use (Vision) を併用       │
│                                                            │
└─────────────────────────────────────────────────────────────┘
```

### 4.3 CI/CD 統合

| 要件 | 推奨ツール | 理由 |
|------|-----------|------|
| 高速・安定 | Playwright MCP | Snapshot Mode で決定論的 |
| 自己修復 | Stagehand | キャッシュ + AI 再クエリ |
| レガシーサイト | Skyvern | Vision ベースで属性不要 |

**CI/CD パイプライン例**:

```yaml
# .github/workflows/e2e.yml
jobs:
  e2e-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run E2E Tests
        run: |
          # Stagehand でテスト実行（キャッシュ有効）
          npx stagehand run e2e/plans/*.md

          # 失敗時: Skyvern で Vision ベース再試行
          if [ $? -ne 0 ]; then
            skyvern run --vision-only e2e/plans/*.md
          fi
```

### 4.4 手動 QA 支援

| 要件 | 推奨ツール | 理由 |
|------|-----------|------|
| ノンエンジニア向け | Comet | 自然言語で直接操作 |
| ロケーター取得 | Comet AI | DevTools 不要で要素情報取得 |
| 複雑なワークフロー | browser-use | Python スクリプトで柔軟に |

---

## 5. パターンとアンチパターン

### 5.1 推奨パターン

#### パターン1: ハイブリッドフォールバック

**状況**: a11y 属性が不安定なサイトのテスト

**実装**:

```python
# browser-use: DOM 優先、失敗時に Vision フォールバック
agent = Agent(
    task="Click the login button",
    llm=ChatOpenAI(model="gpt-4o"),
    use_vision=True,  # Vision を有効化
    vision_fallback=True  # DOM 失敗時のみ Vision 使用
)
```

**利点**:
- 通常は高速な DOM ベース
- 属性なし要素でも Vision でカバー

#### パターン2: A11y Tree + キャッシュ

**状況**: 安定した UI の高頻度テスト

**実装**:

```typescript
// Stagehand: キャッシュで 2 回目以降高速化
const stagehand = new Stagehand({
  cacheEnabled: true,  // セレクタキャッシュ
  selfHealing: true    // 破損時自動修復
});
```

**利点**:
- 初回のみ AI 呼び出し、以降はキャッシュ
- セレクタ破損時も自動修復

### 5.2 アンチパターン

#### アンチパターン1: Vision-Only on Every Run

**問題**: 毎回スクリーンショット解析でコスト・速度悪化

**代替案**: キャッシュ + フォールバック戦略

#### アンチパターン2: A11y Tree Only for Unknown Sites

**問題**: 未知サイトで a11y 属性がないと完全失敗

**代替案**: Vision フォールバックを必ず設定

---

## 6. パフォーマンスと最適化

### 6.1 ベンチマーク比較（WebVoyager）

| ツール | スコア | 特徴 |
|--------|--------|------|
| browser-use | 89.1% | ハイブリッド方式で最高精度 |
| Skyvern | 85.8% | 純粋 Vision で安定 |
| Agent-E | 73.1% | 従来型エージェント |

### 6.2 速度・コストトレードオフ

```
速度（高速 → 低速）

Playwright MCP (Snapshot)  ████████████████████  最速
Stagehand (Cached)         ██████████████████░░  高速
Stagehand (Initial)        ██████████████░░░░░░  中速
browser-use (DOM-only)     ████████████░░░░░░░░  中速
browser-use (Vision)       ████████░░░░░░░░░░░░  やや遅
Skyvern                    ████░░░░░░░░░░░░░░░░  低速
```

```
コスト（低 → 高）

Playwright MCP (Snapshot)  ████░░░░░░░░░░░░░░░░  最低
Stagehand (Cached)         ████░░░░░░░░░░░░░░░░  低
Stagehand (Initial)        ████████░░░░░░░░░░░░  中
browser-use (DOM-only)     ████████░░░░░░░░░░░░  中
browser-use (Vision)       ████████████░░░░░░░░  やや高
Skyvern                    ████████████████░░░░  高
```

### 6.3 最適化テクニック

1. **キャッシュ活用**: Stagehand の ActionCache で 2 回目以降高速化
2. **Vision 条件付き**: `use_vision=True, vision_fallback=True` で必要時のみ
3. **並列実行**: Playwright の並列ワーカーで複数シナリオ同時実行
4. **モデル選択**: Stagehand の Multi-Model Router で用途別に最適モデル

---

## 7. 制限事項と注意点

### 7.1 既知の制限

| ツール | 制限事項 |
|--------|----------|
| **Stagehand** | A11y Tree 依存、属性なし要素は Hybrid Mode 必須 |
| **browser-use** | Vision 有効時のコスト増、Python 限定 |
| **Skyvern** | 速度・コスト、Canvas/WebGL 苦手 |
| **Playwright MCP** | エンタープライズ機能不足（CAPTCHA、2FA） |
| **Comet** | スクリーンショット非使用、非標準 UI 苦手、招待制 |

### 7.2 a11y 属性なしでの動作まとめ

| ツール | 動作可否 | 方法 | 注意点 |
|--------|----------|------|--------|
| Stagehand | △ | Hybrid Mode | `experimental: true` 必要 |
| browser-use | ○ | Vision 有効化 | `use_vision=True` |
| Skyvern | ◎ | デフォルト | コスト・速度注意 |
| Playwright MCP | △ | Vision Mode | 非推奨、遅い |
| Comet | × | 不可 | スクリーンショット非使用 |

### 7.3 セキュリティ考慮事項

- **認証情報**: シナリオに直接書かず環境変数使用
- **LLM API**: API キー管理、リクエストログの機密性
- **Vision データ**: スクリーンショットに機密情報が含まれる可能性

---

## 8. 2025-2026 トレンド

### 8.1 MCP の標準化

> "Using MCP will be the de facto standard for integrating AI agents with developer environments."

- Playwright MCP、Chrome DevTools MCP、Selenium MCP などが登場
- AI エージェントと開発環境の統合が標準化

### 8.2 ハイブリッドアプローチの主流化

> "The future is hybrid—not just in the tools themselves, but in our approach to building automations."

- コードの精度 + AI の柔軟性
- 予測可能部分はコード、動的部分は AI

### 8.3 Vision モデルの進化

- 純粋 Vision アプローチの精度向上
- WebVoyager で DOM ベースを上回るケースも

---

## 9. まとめと推奨事項

### 9.1 総評

自然言語 E2E テストツールは、**要素特定方式**と**ユースケース**で選択が決まる。a11y 属性なしでの動作が必要な場合は **Vision 方式**（browser-use、Skyvern）を、速度・コスト優先なら **A11y Tree 方式**（Stagehand、Playwright MCP）を選択。

### 9.2 選定フローチャート

```
a11y 属性が十分にある？
├─ YES → 速度優先？
│        ├─ YES → Stagehand (キャッシュ) or Playwright MCP
│        └─ NO → browser-use (DOM-only)
└─ NO → コスト許容？
         ├─ YES → Skyvern (Pure Vision)
         └─ NO → browser-use (Vision フォールバック)
```

### 9.3 ユースケース別最終推奨

| ユースケース | 第1推奨 | 第2推奨 | 備考 |
|-------------|---------|---------|------|
| **Comet 連携** | Comet 内蔵 | browser-use | Comet の制限を補完 |
| **Claude Code 連携** | Playwright MCP | Stagehand | MCP 統合が自然 |
| **CI/CD** | Stagehand | Playwright MCP | キャッシュ + 自己修復 |
| **QA 支援** | Comet | browser-use | ノンエンジニア向け |
| **a11y 属性なし** | browser-use | Skyvern | Vision 必須 |

---

## 参考リソース

### 公式リソース

- [Stagehand Documentation](https://docs.stagehand.dev/)
- [browser-use GitHub](https://github.com/browser-use/browser-use)
- [Skyvern Documentation](https://www.skyvern.com/docs/introduction)
- [Playwright MCP GitHub](https://github.com/microsoft/playwright-mcp)
- [Comet Browser](https://www.perplexity.ai/comet)

### 学習リソース

- [Playwright MCP Comprehensive Guide](https://medium.com/@bluudit/playwright-mcp-comprehensive-guide-to-ai-powered-browser-automation-in-2025-712c9fd6cffa)
- [Stagehand vs Playwright & Selenium](https://apidog.com/blog/stagehand/)
- [Browser-Use: Open-Source AI Agent](https://www.labellerr.com/blog/browser-use-agent/)

---

## Sources

- [Stagehand: A browser automation SDK built for developers and LLMs](https://www.stagehand.dev/)
- [Stagehand v3: The Fastest AI-Ready Automation Framework](https://www.browserbase.com/blog/stagehand-v3)
- [Stagehand observe() Documentation](https://docs.stagehand.dev/v3/basics/observe)
- [Why Stagehand Is Moving Beyond Playwright](https://www.browserbase.com/blog/stagehand-playwright-evolution-browser-automation)
- [Browser-Use: Open-Source AI Agent For Web Automation](https://www.labellerr.com/blog/browser-use-agent/)
- [browser-use GitHub](https://github.com/browser-use/browser-use)
- [Skyvern GitHub](https://github.com/Skyvern-AI/skyvern)
- [How Skyvern Reads and Understands the Web](https://www.skyvern.com/blog/how-skyvern-reads-and-understands-the-web)
- [Playwright MCP Comprehensive Guide 2025](https://medium.com/@bluudit/playwright-mcp-comprehensive-guide-to-ai-powered-browser-automation-in-2025-712c9fd6cffa)
- [Playwright MCP Reviews and Alternatives 2025](https://www.skyvern.com/blog/playwright-mcp-reviews-and-alternatives-2025/)
- [Understanding Comet: The automation browser's strengths and limits](https://www.harness.io/blog/reverse-engineering-comet)
- [AI Browser Automation with Comet: Locators & Test Data](https://medium.com/@gauravkhuraana/ai-browser-automation-with-comet-locators-test-data-without-devtools-3c7421b6468d)
- [AI Engineering Trends in 2025: Agents, MCP and Vibe Coding](https://thenewstack.io/ai-engineering-trends-in-2025-agents-mcp-and-vibe-coding/)
- [5 Key Trends Shaping Agentic Development in 2026](https://thenewstack.io/5-key-trends-shaping-agentic-development-in-2026/)
- [Chrome DevTools MCP for your AI agent](https://developer.chrome.com/blog/chrome-devtools-mcp)
