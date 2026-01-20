# Discussion: CDP Accessibility + DOM 要素特定

このファイルは追加調査・議論・フォローアップ用です。

---

## 議論: a11y対応とE2Eテストの関係

### 質問: 全てa11yになっていれば要素特定は容易？

**回答: Yes、ただし条件付き**

フロントエンドが適切にa11y対応されていれば、E2Eテストでの要素特定は非常に容易になる:

```javascript
// A11y 対応済みなら、セマンティックなセレクタが使える
await page.getByRole('button', { name: 'ログイン' }).click();
await page.getByRole('textbox', { name: 'メールアドレス' }).fill('test@example.com');
await page.getByLabel('パスワード').fill('secret');
```

**なぜ容易か:**
1. DOM構造に依存しない: `div > div > button.login-btn` のような脆弱なセレクタが不要
2. リファクタリング耐性: HTML構造が変わってもrole/nameが同じなら動く
3. 可読性が高い: テストコードが「何をしているか」が明確

### しかし「全てa11y対応」は現実的か？

a11yツリーに含まれない要素が存在する:

| 要素 | a11yツリー | 対応策 |
|------|------------|--------|
| 意味のないdiv/span装飾 | ✗ | `data-testid` で補完 |
| Canvas/WebGL内部 | ✗ | Vision または別手段 |
| aria-hidden="true" | ✗ | DOM直接アクセス |
| Closed Shadow DOM | △ | 開発者に依頼 |

### 要素特定戦略の比較

```
┌─────────────────────────────────────────────────────────────────┐
│                  要素特定戦略の比較                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  戦略1: a11y 優先                                               │
│  ├─ getByRole, getByLabel, getByText を使用                     │
│  ├─ 利点: ユーザー視点、リファクタリング耐性、a11y改善も促進    │
│  └─ 欠点: 非セマンティック要素は特定不可                        │
│                                                                 │
│  戦略2: data-testid 優先                                        │
│  ├─ getByTestId を使用                                          │
│  ├─ 利点: どの要素でも特定可能、明示的                          │
│  └─ 欠点: 本番コードに「テスト用属性」が混入                    │
│                                                                 │
│  戦略3: ハイブリッド（推奨）                                    │
│  ├─ まずa11yセレクタを試す                                      │
│  ├─ a11yで特定できない要素のみdata-testid                       │
│  └─ 結果: a11y改善のインセンティブ + 全要素カバー              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 実務的な結論

1. **a11y対応を進める価値は高い**: E2Eテストだけでなく、スクリーンリーダー対応、AIブラウザ自動化（Playwright MCP等）にも有効
2. **100%は現実的でない**: 装飾要素やCanvas等があるため、補完手段は必要
3. **推奨戦略**: a11y を徹底し、例外的なケースのみ data-testid

---

## 議論: getByTestId は本当に必要か？

### 結論: 正しく実装されていれば getByTestId は基本不要

Testing Library の公式ドキュメントでも **getByTestId は最後の手段** と明記:

```
優先順位（公式推奨）:
1. getByRole        ← ユーザーが認識する方法
2. getByLabelText   ← フォーム要素
3. getByPlaceholderText
4. getByText        ← 表示テキスト
5. getByDisplayValue
6. getByAltText     ← 画像
7. getByTitle
8. getByTestId      ← 最後の手段
```

### getByTestId が「必要になる」のは実装の問題

```
┌─────────────────────────────────────────────────────────────────┐
│              getByTestId が必要になるケース                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ケース                        本来の解決策                     │
│  ─────────────────────────────────────────────────────────────  │
│  アイコンのみのボタン          → aria-label を付ける            │
│  意味のない div                → button, nav 等に変える         │
│  同名のボタンが複数            → 親要素の構造で区別 or 名前変更 │
│  動的に生成されるリスト項目    → getByRole('listitem') + 絞り込み│
│                                                                 │
│  → 全部「実装を直せば解決」                                     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 外部QAの視点での問題

```
外部QA:
├─ コードを変更できない
├─ data-testid を追加してもらうには依頼が必要
├─ 依頼しても「なぜ必要？」と聞かれる
└─ 結局 CSS セレクタで頑張る → 壊れる → 修正依頼 → 無限ループ

↓ 本質的な問題

「ちゃんと実装されていれば」外部QAも
getByRole / getByLabel / getByText だけでテストが書ける
```

### 議論の転換: data-testid ではなく a11y 品質を求める

外部QAからフロントエンドチームへの依頼を変える:

| ❌ 従来の依頼 | ✅ 本質的な依頼 |
|--------------|----------------|
| 「data-testid 追加して」 | 「このボタンにアクセシブル名がない」 |
| 「このdivにid振って」 | 「この要素はbutton roleであるべき」 |
| 「要素特定できない」 | 「a11y違反があるので修正して」 |

**メリット:**
- QAの依頼が「テストのため」ではなく「品質改善」になる
- フロントエンド側も「ユーザーのため」と納得しやすい
- 結果的にテストも書きやすくなる

### 現実的な例外（data-testid が許容されるケース）

```
理想: data-testid ゼロ、全て a11y セレクタで特定

例外（仕方ないケース）:
├─ レガシーコードで a11y 対応が困難
├─ サードパーティ製コンポーネント（内部を変更できない）
├─ 装飾要素だがテストでは必要（ローディングスピナー等）
└─ Canvas/WebGL（そもそも a11y 対象外）
```

### getByTestId は「実装の問題を隠蔽する逃げ道」

data-testid を安易に使うと:
1. **a11y 改善のインセンティブが消える**: テストは通るが、スクリーンリーダーでは使えない
2. **本番コードにテスト用属性が混入**: 本来不要なもの
3. **AIブラウザ自動化の恩恵を受けられない**: a11y ツリーに data-testid は含まれない

---

## 議論: アクセシビリティツリーとAIブラウザ自動化

### 結論: a11y ツリーがしっかりしていれば AI は自然言語でほぼ動く

```
┌─────────────────────────────────────────────────────────────────┐
│            AI ブラウザ自動化の動作原理                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ユーザー指示（自然言語）                                       │
│  「ログインボタンをクリックして」                               │
│           │                                                     │
│           ▼                                                     │
│  AI (Claude/GPT)                                                │
│  「"ログイン" という名前の button を探す」                      │
│           │                                                     │
│           ▼                                                     │
│  Playwright MCP / Stagehand                                     │
│  → Accessibility.getFullAXTree() で a11y ツリー取得            │
│  → role=button, name="ログイン" を検索                         │
│  → 見つかれば即クリック実行                                    │
│           │                                                     │
│           ▼                                                     │
│  成功！                                                         │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### なぜ a11y ツリーが重要か

| AI への入力 | a11y 対応済み | a11y 未対応 |
|------------|---------------|-------------|
| 「送信ボタンを押して」 | ✅ `role=button, name="送信"` で即特定 | ❌ `<div class="btn-xyz">` 見つからない |
| 「メールを入力して」 | ✅ `role=textbox, name="メール"` で即特定 | ❌ `<input>` が複数あり判別不能 |
| 「メニューを開いて」 | ✅ `role=button, name="メニュー"` で即特定 | ❌ ハンバーガーアイコンのみ、名前なし |

### Playwright MCP の Snapshot Mode

```yaml
# AI が受け取る a11y スナップショット（YAML形式）
- ref: e1
  role: navigation
  name: "メインナビゲーション"
  children:
    - ref: e2
      role: link
      name: "ホーム"
    - ref: e3
      role: link
      name: "製品"
    - ref: e4
      role: button
      name: "ログイン"
```

AI はこのスナップショットを見て「ログインボタンは e4」と判断し、`click(ref: e4)` を実行。

**a11y ツリーが正しければ:**
- AI は自然言語の指示をそのまま理解
- セレクタを書く必要がない
- 「〜をクリック」「〜に入力」が直感的に動く

### a11y が不十分だと AI はどうなるか

```
ユーザー: 「検索ボタンをクリックして」

a11y スナップショット:
- ref: e1
  role: generic      ← div
  name: ""           ← 名前なし
  children:
    - ref: e2
      role: img      ← アイコン画像
      name: ""       ← alt なし

AI: 「検索ボタン...見つかりません」
    または
AI: 「これかな？」→ 間違った要素をクリック
```

### 結論: a11y = AI ブラウザ自動化の基盤

```
┌─────────────────────────────────────────────────────────────────┐
│                    a11y の波及効果                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  a11y 対応する                                                  │
│       │                                                         │
│       ├─→ スクリーンリーダーで使える（本来の目的）              │
│       │                                                         │
│       ├─→ E2E テストが書きやすい（getByRole で安定）            │
│       │                                                         │
│       ├─→ AI ブラウザ自動化が動く（自然言語で操作可能）         │
│       │                                                         │
│       └─→ 外部QAが楽になる（コード変更依頼不要）                │
│                                                                 │
│  → 一石四鳥                                                     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### フロントエンドチームへの説得ポイント

1. **a11y は「福祉」ではなく「品質基盤」**
   - テスト容易性、AI 対応、アクセシビリティが全て繋がっている

2. **data-testid を書く手間 vs aria-label を書く手間**
   - どうせ属性を追加するなら、ユーザーにも AI にも使える a11y 属性を

3. **AI ブラウザ自動化は今後のトレンド**
   - Playwright MCP、Stagehand、browser-use 等が急速に普及
   - a11y 対応していないサイトは AI で操作できない時代が来る

---

## 議論: AI ブラウザとスクリーンリーダーの関係

### 原理は同じ、方向が逆

```
┌─────────────────────────────────────────────────────────────────┐
│                    同じ a11y ツリーを使う                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  AI ブラウザ自動化                スクリーンリーダー             │
│  ─────────────────                ──────────────────             │
│  a11y ツリーを「読んで」          a11y ツリーを「読んで」        │
│  要素を「操作する」               ユーザーに「伝える」           │
│                                                                 │
│  入力: 自然言語 → 操作           出力: a11y 情報 → 音声         │
│                                                                 │
│         どちらも a11y ツリーが情報源                            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

| AI で動く | スクリーンリーダーで使える |
|-----------|---------------------------|
| ✅ 「ログインボタンをクリック」が動く | ✅ 「ログイン、ボタン」と読み上げられる |
| ❌ AI が要素を見つけられない | ❌ 読み上げられない or 意味不明 |

**同じ a11y ツリーを参照しているので、片方で動けばもう片方も動く**

### スクリーンリーダーの方が要件が厳しい

```
┌─────────────────────────────────────────────────────────────────┐
│                    要件の厳しさ比較                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  緩い ◀─────────────────────────────────────────────▶ 厳しい   │
│                                                                 │
│  AI ブラウザ        E2E テスト        スクリーンリーダー         │
│      │                  │                    │                  │
│      │                  │                    │                  │
│  「見つかれば      「特定できれば      「使えなければ            │
│    動けばOK」        テスト通る」        ユーザーが困る」        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 具体的な違い

| 観点 | AI ブラウザ | スクリーンリーダー |
|------|------------|-------------------|
| 要素特定 | 見つかればOK | 見つかればOK |
| 読み上げ順序 | 気にしない | 論理的な順序が必須 |
| フォーカス管理 | 気にしない | Tab 移動が自然でないと詰む |
| 状態変化の通知 | 気にしない | aria-live 等で通知必須 |
| エラーメッセージ | 気にしない | 関連付け必須 (aria-describedby) |
| モーダル/ダイアログ | 開けばOK | フォーカストラップ必須 |
| 曖昧さへの耐性 | AI が推測してくれる | ユーザーが混乱する |

### 包含関係

```
スクリーンリーダーで使える
        ↓
a11y 要件を満たしている（厳しい基準クリア）
        ↓
AI ブラウザは余裕で動く
        ↓
E2E テストも楽に書ける

────────────────────────────

AI ブラウザで動く
        ↓
最低限の a11y はある
        ↓
スクリーンリーダーで使えるかは「別途確認が必要」
```

### 品質基準としての位置づけ

```
スクリーンリーダー対応 ⊃ E2E テスト容易性 ⊃ AI ブラウザ対応

（厳しい）                                    （緩い）
```

**スクリーンリーダー対応を基準にすると、他は全部カバーできる**

### 主要なスクリーンリーダー

| ツール | OS | 価格 | 備考 |
|--------|-----|------|------|
| **NVDA** | Windows | 無料 | 開発者のテスト用途に最適 |
| **JAWS** | Windows | 有料（高額） | 企業で多い |
| **VoiceOver** | macOS/iOS | 無料（OS内蔵） | Cmd+F5 で起動 |
| **TalkBack** | Android | 無料（OS内蔵） | - |
| **Narrator** | Windows | 無料（OS内蔵） | 簡易用途 |

### 提案: 品質基準を「スクリーンリーダーで使えるレベル」に設定

フロントエンドチームへ:
- 「スクリーンリーダーで使えるレベル」を目指せば
- E2E テストも書きやすくなり
- AI ブラウザ自動化も動くようになる
- 一石三鳥

---

## 議論: フロントエンド開発へのガードレール導入

### 問題の構造

```
┌─────────────────────────────────────────────────────────────────┐
│                    現状のギャップ                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  フロントエンド開発者                    QA / 自動化エンジニア   │
│  ├─ 「動けばOK」                        ├─ 「要素が特定できない」│
│  ├─ a11yは後回し                        ├─ 「セレクタが壊れた」  │
│  └─ data-testidは面倒                   └─ 「毎回依頼が必要」    │
│                                                                 │
│                    ↓ 結果                                       │
│         QAが毎回「ここにid追加して」と依頼する地獄              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 解決策: ガードレール実装

#### 1. ESLintプラグインによる強制

**eslint-plugin-jsx-a11y**:
```bash
npm install --save-dev eslint-plugin-jsx-a11y
```

```json
{
  "extends": ["plugin:jsx-a11y/recommended"],
  "rules": {
    "jsx-a11y/alt-text": "error",
    "jsx-a11y/label-has-associated-control": "error"
  }
}
```

**eslint-plugin-testing-library**:
```bash
npm install --save-dev eslint-plugin-testing-library
```

```json
{
  "extends": ["plugin:testing-library/react"],
  "rules": {
    "testing-library/prefer-screen-queries": "error",
    "testing-library/no-container": "error"
  }
}
```

**カスタムルール: data-testid強制**:
```javascript
// rules/require-data-testid-on-interactive.js
module.exports = {
  meta: {
    type: 'problem',
    docs: { description: 'Require data-testid on interactive elements' }
  },
  create(context) {
    return {
      JSXOpeningElement(node) {
        const isInteractive = ['button', 'a', 'input', 'select', 'textarea']
          .includes(node.name.name);
        if (!isInteractive) return;

        const hasTestId = node.attributes.some(
          attr => attr.name?.name === 'data-testid'
        );
        if (!hasTestId) {
          context.report({
            node,
            message: `Interactive element <${node.name.name}> must have data-testid`
          });
        }
      }
    };
  }
};
```

#### 2. CIでのa11yチェック

**axe-core + Playwright**:
```bash
npm install --save-dev axe-core axe-playwright
```

```javascript
// tests/accessibility.spec.ts
import { test, expect } from '@playwright/test';
import { injectAxe, checkA11y } from 'axe-playwright';

test('should not have a11y violations', async ({ page }) => {
  await page.goto('https://example.com');
  await injectAxe(page);
  const results = await checkA11y(page);
  expect(results.violations).toHaveLength(0);
});
```

**GitHub Actions**:
```yaml
name: Accessibility Tests
on: [push, pull_request]
jobs:
  a11y:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npx playwright install --with-deps
      - run: npm run test:a11y
```

**pa11y-ci**:
```bash
npm install --save-dev pa11y-ci
```

```json
// .pa11yci.json
{
  "runners": ["axe"],
  "standard": "WCAG2AA",
  "urls": [
    "https://example.com",
    "https://example.com/about"
  ]
}
```

**Lighthouse CI**:
```json
// lighthouserc.json
{
  "ci": {
    "assert": {
      "assertions": {
        "categories:accessibility": ["error", { "minScore": 0.90 }]
      }
    }
  }
}
```

#### 3. UIコンポーネントライブラリでの強制

**testIdを必須Propsにする**:
```typescript
interface ButtonProps {
  testId: string;  // 必須
  children: React.ReactNode;
}

const Button = ({ testId, children, ...props }: ButtonProps) => (
  <button data-testid={testId} {...props}>
    {children}
  </button>
);
```

**MUIでの設定**:
```jsx
<TextField
  inputProps={{
    'data-testid': 'email-input',
    'aria-label': 'Email address'
  }}
/>
```

#### 4. Storybookでのa11y可視化

```bash
npm install --save-dev @storybook/addon-a11y
```

```javascript
// .storybook/main.js
module.exports = {
  addons: ['@storybook/addon-a11y']
};
```

```javascript
// .storybook/preview.js
export const parameters = {
  a11y: {
    config: {
      rules: [
        { id: 'button-name', enabled: true },
        { id: 'color-contrast', enabled: true }
      ]
    }
  }
};
```

### 組織的なアプローチ

| アプローチ | 効果 | 難易度 |
|-----------|------|--------|
| **Lintルール導入** | 中（回避される） | 低 |
| **UIライブラリで強制** | 高（使わざるを得ない） | 中 |
| **Definition of Done に含める** | 高（PRレビューで指摘） | 中 |
| **フロントエンド研修** | 中（意識は変わる） | 低 |
| **QAと開発の席を近くに** | 高（対話が増える） | 組織次第 |

### 現実的な第一歩

1. **まず小さく始める**: 新規コンポーネントのみルール適用
2. **成功事例を作る**: 「a11y対応したらテスト作成が半分の時間になった」
3. **開発者のメリットを示す**: AIブラウザ自動化（Playwright MCP等）も使えるようになる

---

## ガードレール実装チェックリスト

### ESLint/Linting 段階
- [ ] `eslint-plugin-jsx-a11y` を設定
- [ ] `eslint-plugin-testing-library` を設定
- [ ] カスタムルール: `data-testid` 形式を統一 (kebab-case推奨)
- [ ] Pre-commit hook (husky) で lint チェック実行

### ローカル開発段階
- [ ] axe-linter (VS Code Extension) インストール
- [ ] Storybook addon-a11y を有効化
- [ ] Story ごとに a11y violations を確認

### CI/CD 段階
- [ ] axe-core (Playwright) または pa11y-ci を設定
- [ ] GitHub Actions で自動テスト実行
- [ ] Lighthouse CI で複数ページ一括チェック
- [ ] artifact 出力で詳細レポート記録

### コンポーネント実装段階
- [ ] セマンティック HTML 使用（div ではなく button）
- [ ] ARIA 属性の適切な設定
- [ ] `data-testid` を kebab-case で統一
- [ ] テスト: アクセシビリティクエリ優先

---

## 追加調査候補

### 1. 実際のコード検証
- Stagehand の実装コード詳細分析
- Playwright MCP の Serializer 実装

### 2. パフォーマンスベンチマーク
- 大規模サイトでの getFullAXTree 所要時間
- depth パラメータによる最適化効果

### 3. WebDriver BiDi との比較
- Firefox での A11y ツリー取得方法
- 将来の標準化動向

---

## 未解決の疑問

- [ ] Closed Shadow DOM を CDP で完全に pierce できるケースはあるか
- [ ] Firefox の WebDriver BiDi 実装状況の詳細
- [ ] Canvas 内部要素の ARIA ツリー構築の標準化動向

---

## 関連レポート

- [natural-language-e2e-testing-tools](../natural-language-e2e-testing-tools/REPORT.md): 自然言語E2Eテストツール全般
- [natural-language-e2e-scenario-management](../natural-language-e2e-scenario-management/REPORT.md): シナリオ管理方法

---

## メモ

### backendNodeId vs NodeId の使い分け

```
NodeId:
- DOM.enable() 後に有効
- クライアントにプッシュ済みのノード用
- メッセージ間で一貫性あり

BackendNodeId:
- 常に使用可能
- プッシュ前のノードも参照可能
- A11y と DOM の橋渡しに使用
```

### Stagehand の複合 ID 戦略

```
問題: backendNodeId は iframe 間で一意ではない

解決:
frameIndex + "_" + backendNodeId = 一意の複合 ID

例: "frame_0_node_123", "frame_1_node_123"
```

---

## 参考リソース・ソース

### Testing Library クエリ優先度

- [About Queries | Testing Library](https://testing-library.com/docs/queries/about/) - 公式ドキュメント。getByRole を最優先、getByTestId は最後の手段と明記
- [Common mistakes with React Testing Library - Kent C. Dodds](https://kentcdodds.com/blog/common-mistakes-with-react-testing-library) - Testing Library 作者による ベストプラクティス
- [getByTestId: The Most Overused Query - Derek N. Davis](https://derekndavis.com/posts/getbytestid-overused-react-testing-library) - getByTestId の過剰使用問題を解説

### アクセシビリティツリー

- [Accessibility tree - MDN Web Docs](https://developer.mozilla.org/en-US/docs/Glossary/Accessibility_tree) - アクセシビリティツリーの定義と4つのプロパティ（Name, Description, Role, State）
- [What Is a Website's Accessibility Tree? - BOIA](https://www.boia.org/blog/what-is-a-websites-accessibility-tree) - a11y ツリーがスクリーンリーダーにどう使われるかを解説
- [The Accessibility Tree - web.dev](https://web.dev/the-accessibility-tree/) - Google による解説

### AI ブラウザ自動化と a11y

- [Playwright MCP - GitHub](https://github.com/microsoft/playwright-mcp) - 公式リポジトリ。Accessibility snapshot を使う理由を記載
- [Playwright MCP: Comprehensive Guide 2025 - Medium](https://medium.com/@bluudit/playwright-mcp-comprehensive-guide-to-ai-powered-browser-automation-in-2025-712c9fd6cffa) - Snapshot Mode の詳細解説
- [Playwright-MCP Deep Dive - zstack-cloud](https://www.zstack-cloud.com/blog/playwright-mcp-deep-dive-the-perfect-combination-of-large-language-models-and-browser-automation/) - 「Accessibility Tree was originally created to help people with disabilities... Screen readers, braille displays, voice control systems — they all rely on it」
- [Accessibility First: WCAG Makes Your Content Easier for People—and for AI - UsableNet](https://blog.usablenet.com/llm-ready-accessibility-wcag) - WCAG 対応が AI にも有効という視点

### スクリーンリーダー

- [NV Access - NVDA](https://www.nvaccess.org/) - NVDA 公式サイト（無料ダウンロード）
- [Getting Started Testing with NVDA - Harvard](https://accessibility.huit.harvard.edu/nvda) - 開発者向け NVDA 入門
- [Using NVDA to Test Web Accessibility - AudioEye](https://www.audioeye.com/post/nvda-screen-reader-web-accessibility/) - 「NVDA tends to uncover 90% of screen reader compatibility issues on its own」
- [WebAIM Screen Reader Survey 2024](https://webaim.org/projects/screenreadersurvey10/) - NVDA が 65.6% で最も使用されている
- [Guide to Screen Reader Accessibility Testing - Be Accessible](https://beaccessible.com/post/screen-reader-accessibility-testing/) - スクリーンリーダーテストの方法論

### ガードレール実装ツール

#### ESLint プラグイン
- [eslint-plugin-jsx-a11y - GitHub](https://github.com/jsx-eslint/eslint-plugin-jsx-a11y) - 静的 AST チェッカー、Create React App に標準搭載
- [eslint-plugin-jsx-a11y - npm](https://www.npmjs.com/package/eslint-plugin-jsx-a11y) - 11,000+ プロジェクトが使用
- [Accessibility auditing with react-axe and eslint-plugin-jsx-a11y - web.dev](https://web.dev/articles/accessibility-auditing-react) - Google による React a11y 監査ガイド
- [eslint-plugin-testing-library - GitHub](https://github.com/testing-library/eslint-plugin-testing-library) - Testing Library ベストプラクティス強制

#### CI チェッカー
- [axe-core - GitHub](https://github.com/dequelabs/axe-core) - 30億回以上ダウンロード、グローバルスタンダード
- [axe-core by Deque](https://www.deque.com/axe/axe-core/) - 「Find on average 57% of WCAG issues automatically」「Zero false positives」
- [Axe DevTools CI/CD Integration](https://www.deque.com/axe/devtools/) - GitHub, Jenkins, SonarQube 等と統合
- [pa11y-ci - GitHub](https://github.com/pa11y/pa11y-ci) - CI 環境用軽量ツール
- [Lighthouse CI - GitHub](https://github.com/GoogleChrome/lighthouse-ci) - Google 公式、axe-core を内部で使用

#### Storybook
- [Storybook Accessibility Testing](https://storybook.js.org/docs/8/writing-tests/accessibility-testing) - 公式ドキュメント
- [@storybook/addon-a11y - npm](https://www.npmjs.com/package/@storybook/addon-a11y) - axe-core 統合アドオン

### WCAG

- [WCAG 2.1 Guidelines - W3C](https://www.w3.org/TR/WCAG21/) - 公式仕様
- [What the WCAG 3.0 Draft Tells Us - Pivotal Accessibility](https://www.pivotalaccessibility.com/2025/09/what-the-wcag-3-0-draft-tells-us-about-the-future-of-digital-accessibility/) - WCAG 3.0 ドラフト解説（2025年9月）
- [Techniques for WCAG - PowerMapper](https://www.powermapper.com/tests/screen-readers/wcag/) - スクリーンリーダー対応テクニック

### コンポーネントライブラリ
- [Radix UI Accessibility](https://www.radix-ui.com/docs/primitives/overview/accessibility)
- [Chakra UI](https://chakra-ui.com/)
- [MUI Accessibility](https://mui.com/material-ui/guides/accessibility/)
