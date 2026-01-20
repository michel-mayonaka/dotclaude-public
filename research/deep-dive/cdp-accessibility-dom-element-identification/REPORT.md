---
prompt: "chrome-devtoolsでa11y + domでの要素特定をどの程度行えるかを技術・実例から調べてほしい"
date: 2026-01-20 21:15
skill: research/deep-dive
skill_version: v1.2.0
skill_hash: e2bbc82
model: claude-opus-4-5-20251101
tags:
  - dev-workflow/browser-automation
  - dev-workflow/e2e-testing
  - reference/cdp-api
hearing:
  - question: "Chrome DevToolsでのA11y + DOM要素特定について、特に知りたい側面はどれですか？"
    answer: "全て（CDP API詳細、実装例、要素特定精度）"
  - question: "想定している利用シーンを教えてください"
    answer: "AIブラウザ自動化、E2Eテストツール開発、純粋な技術理解"
---

# Chrome DevTools Protocol (CDP) による A11y + DOM 要素特定 詳細調査レポート

## エグゼクティブサマリー

Chrome DevTools Protocol (CDP) は、**Accessibility ドメイン**と **DOM ドメイン**の2つのAPIを通じて要素特定を行う。Accessibility ドメインの `getFullAXTree` はセマンティック情報（role, name, description）を提供し、DOM ドメインの `querySelector` / `performSearch` は構造的検索を提供する。両者を組み合わせることで、**backendNodeId** を介した相互マッピングが可能となり、Playwright MCP や Stagehand などの AI ブラウザ自動化ツールの基盤となっている。ただし、**Canvas/WebGL**、**クローズド Shadow DOM**、**クロスオリジン iframe**、**aria-hidden 要素**などには本質的な限界がある。

---

## 1. 基本概念

### 1.1 定義と背景

**Chrome DevTools Protocol (CDP)** は、Chromium ベースブラウザの内部機能を外部から制御・監視するためのプロトコル。JSON-RPC 形式で通信し、DOM、ネットワーク、デバッガ、アクセシビリティなど複数の**ドメイン**に分かれている。

**歴史的背景**:
- **2013年**: CDP の初期バージョンが Chrome に搭載
- **2017年**: Puppeteer が CDP を活用した自動化ライブラリとしてリリース
- **2020年**: Playwright が CDP を抽象化した高レベル API を提供
- **2025年**: Playwright MCP、Stagehand が CDP を AI エージェント向けに活用

### 1.2 解決する問題

| 従来の課題 | CDP による解決 |
|-----------|---------------|
| DOM 構造に依存した脆弱なセレクタ | Accessibility Tree でセマンティック特定 |
| スクリーンリーダーとの乖離 | 同一の A11y 情報を取得可能 |
| iframe/Shadow DOM の分断 | CDP セッションで統一的にアクセス |
| 動的 UI の追跡困難 | リアルタイムイベント監視 |

### 1.3 主要な構成要素

```
┌─────────────────────────────────────────────────────────────┐
│                Chrome DevTools Protocol                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Accessibility ドメイン                  │   │
│  │  • getFullAXTree: 完全なA11yツリー取得              │   │
│  │  • queryAXTree: 名前/ロールでクエリ                 │   │
│  │  • getPartialAXTree: 部分ツリー取得                 │   │
│  └─────────────────────────────────────────────────────┘   │
│                          ↕                                 │
│              backendNodeId で相互参照                      │
│                          ↕                                 │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                  DOM ドメイン                        │   │
│  │  • getDocument: ルートノード取得                    │   │
│  │  • querySelector: CSSセレクタ検索                   │   │
│  │  • performSearch: テキスト/XPath検索                │   │
│  │  • resolveNode: JSオブジェクトへ変換               │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. CDP API 技術詳細

### 2.1 Accessibility ドメイン

#### 主要メソッド

| メソッド | 説明 | 主なパラメータ |
|----------|------|---------------|
| `enable` | ドメイン有効化、AXNodeId の一貫性を保証 | なし |
| `disable` | ドメイン無効化 | なし |
| `getFullAXTree` | 完全な A11y ツリーを取得 | `depth`, `frameId` |
| `getPartialAXTree` | 特定ノードの部分ツリー | `nodeId`, `backendNodeId` |
| `queryAXTree` | 名前・ロールでクエリ | `accessibleName`, `role` |
| `getRootAXNode` | ルートノード取得 | `frameId` |
| `getChildAXNodes` | 子ノード取得 | `id` |
| `getAXNodeAndAncestors` | ノードと祖先を取得 | `nodeId`, `backendNodeId` |

#### AXNode 構造

```typescript
interface AXNode {
  nodeId: AXNodeId;              // A11y ツリー内の一意ID
  ignored: boolean;              // 無視されるか
  role?: AXValue;                // "button", "link", "textbox" 等
  name?: AXValue;                // アクセシブル名
  description?: AXValue;         // 説明
  value?: AXValue;               // 値
  properties?: AXProperty[];     // focusable, disabled 等
  parentId?: AXNodeId;           // 親ノードID
  childIds?: AXNodeId[];         // 子ノードID配列
  backendDOMNodeId?: BackendNodeId;  // DOM との紐付け（重要）
}
```

#### AXValue タイプ

16種類の値型に対応:
- `boolean`, `tristate`, `booleanOrUndefined`
- `idref`, `idrefList`, `integer`
- `node`, `nodeList`
- `number`, `string`, `computedString`
- `token`, `tokenList`
- `domRelation`, `role`, `internalRole`

### 2.2 DOM ドメイン

#### 主要メソッド

| メソッド | 説明 | 主なパラメータ |
|----------|------|---------------|
| `getDocument` | ルート DOM ノード取得 | `depth`, `pierce` |
| `querySelector` | CSS セレクタで検索 | `nodeId`, `selector` |
| `querySelectorAll` | CSS セレクタで全件検索 | `nodeId`, `selector` |
| `performSearch` | テキスト/XPath 検索 | `query`, `includeUserAgentShadowDOM` |
| `getSearchResults` | 検索結果取得 | `searchId`, `fromIndex`, `toIndex` |
| `describeNode` | ノード詳細取得（ドメイン有効化不要） | `nodeId`, `backendNodeId` |
| `resolveNode` | JS オブジェクトへ変換 | `nodeId`, `backendNodeId` |
| `pushNodeByPathToFrontend` | パスでノードをプッシュ | `path` |

#### Node と BackendNodeId の関係

```
┌─────────────────────────────────────────────────────────────┐
│                   Node 識別子の種類                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  NodeId                                                     │
│  ├─ DOM ドメイン有効時のみ使用可能                          │
│  ├─ クライアントにプッシュされたノード用                    │
│  └─ メッセージ間で一貫性あり                               │
│                                                             │
│  BackendNodeId                                              │
│  ├─ 常に使用可能（ドメイン有効化不要）                      │
│  ├─ まだプッシュされていないノードも参照可能               │
│  └─ Accessibility.AXNode.backendDOMNodeId と一致          │
│                                                             │
│  ObjectId (Runtime.RemoteObjectId)                          │
│  └─ JavaScript オブジェクトとして参照                      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 2.3 A11y と DOM の相互マッピング

**Accessibility → DOM**:

```javascript
// 1. A11y ツリーを取得
const { nodes } = await cdp.send('Accessibility.getFullAXTree');

// 2. 目的のノードを見つける（例: ログインボタン）
const loginButton = nodes.find(n =>
  n.role?.value === 'button' &&
  n.name?.value === 'ログイン'
);

// 3. backendDOMNodeId で DOM ノードを取得
const { node } = await cdp.send('DOM.describeNode', {
  backendNodeId: loginButton.backendDOMNodeId
});

// 4. JavaScript オブジェクトとして取得
const { object } = await cdp.send('DOM.resolveNode', {
  backendNodeId: loginButton.backendDOMNodeId
});
```

**DOM → Accessibility**:

```javascript
// 1. DOM からノードを取得
const { root } = await cdp.send('DOM.getDocument');
const { nodeId } = await cdp.send('DOM.querySelector', {
  nodeId: root.nodeId,
  selector: 'button.login'
});

// 2. A11y 情報を取得
const { nodes } = await cdp.send('Accessibility.getPartialAXTree', {
  nodeId: nodeId
});
```

---

## 3. 実装例：主要ツールの内部動作

### 3.1 Playwright MCP

**アーキテクチャ**:

```
┌─────────────────────────────────────────────────────────────┐
│                    Playwright MCP                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  LLM (Claude/GPT)                                          │
│       │                                                    │
│       │ MCP Protocol (JSON-RPC)                            │
│       ▼                                                    │
│  ┌─────────────────────────────────────────────────┐       │
│  │           MCP Server                            │       │
│  │  • browser_snapshot: A11y スナップショット取得  │       │
│  │  • browser_click: 要素クリック                  │       │
│  │  • browser_type: テキスト入力                   │       │
│  └─────────────────────────────────────────────────┘       │
│       │                                                    │
│       │ page.accessibility.snapshot()                      │
│       ▼                                                    │
│  ┌─────────────────────────────────────────────────┐       │
│  │         Playwright Internal                     │       │
│  │  → CDP: Accessibility.getFullAXTree            │       │
│  └─────────────────────────────────────────────────┘       │
│       │                                                    │
│       │ カスタム Serializer                                │
│       ▼                                                    │
│  ┌─────────────────────────────────────────────────┐       │
│  │    YAML 形式のテキスト（LLM 最適化）            │       │
│  │    - ref: e1                                    │       │
│  │      role: textbox                              │       │
│  │      name: "Username or email address"          │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Snapshot Mode の特徴**:

1. `page.accessibility.snapshot()` で A11y ツリーを取得
2. 巨大な JSON を YAML 形式にシリアライズ（トークン削減）
3. 各要素に `ref` ID を付与
4. LLM は ref ID を指定してアクション実行
5. 内部で `getByRole()` / `getByLabel()` に変換

**なぜスクリーンショットではないか**:

| 項目 | Snapshot Mode | Vision Mode |
|------|---------------|-------------|
| 速度 | ◎ 高速 | △ 低速 |
| 精度 | ◎ 構造化データで確実 | △ 解釈誤差あり |
| コスト | 低（Vision モデル不要） | 高 |
| 対応要素 | A11y ツリーにある要素 | 視覚的に見える要素 |

### 3.2 Stagehand

**アーキテクチャ**:

```
┌─────────────────────────────────────────────────────────────┐
│                      Stagehand v3                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────┐       │
│  │    CDP Direct Access (Playwright 非依存)        │       │
│  │    Chrome DevTools Protocol via CDP             │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                 │
│                          ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │    Accessibility.getFullAXTree                  │       │
│  │    → AXNode 配列を取得                          │       │
│  │    → backendDOMNodeId を抽出                   │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                 │
│                          ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │    ID → XPath マッピング構築                    │       │
│  │    • フレーム序数 + backendNodeId = 複合ID      │       │
│  │    • iframe 間で一意性を保証                    │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                 │
│                          ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │    Multi-Model LLM Router                       │       │
│  │    • Claude: 高レベル推論                       │       │
│  │    • GPT-4o: アクション実行                     │       │
│  │    • Gemini: 観察タスク                        │       │
│  └─────────────────────────────────────────────────┘       │
│                          │                                 │
│                          ▼                                 │
│  ┌─────────────────────────────────────────────────┐       │
│  │    Action Cache                                 │       │
│  │    • セレクタをキャッシュ                       │       │
│  │    • 破損時は AI に再クエリ（自己修復）         │       │
│  └─────────────────────────────────────────────────┘       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**iframe 対応の工夫**:

```
問題: backendNodeId は iframe 間で一意ではない

解決策:
┌─────────────────────────────────────────────────────────────┐
│  フレーム序数 (0, 1, 2...) + backendNodeId = 複合ID        │
│                                                             │
│  例: frame_0_node_123, frame_1_node_123                    │
│      → 異なる iframe 内の同一 ID を区別                    │
└─────────────────────────────────────────────────────────────┘

Deep XPath Locator:
/html/body/iframe[2]/iframe[1]/div[3]
↓ 内部処理
1. frameLocator('iframe').nth(1) で frame_2 に移動
2. frameLocator('iframe').nth(0) で frame_1 に移動
3. locator('div').nth(2) で要素を取得
```

### 3.3 Puppeteer accessibility.snapshot()

**interestingOnly フィルター**:

```javascript
// デフォルト: 「興味深い」ノードのみ
const snapshot = await page.accessibility.snapshot();

// 全ノード取得
const fullSnapshot = await page.accessibility.snapshot({
  interestingOnly: false
});
```

**「興味深い」ノードの定義**:
- インタラクティブ要素（button, link, textbox 等）
- 意味のあるセマンティック構造（heading, list 等）
- 無視ノード・generic ロール無名ノードを除外

---

## 4. 要素特定の精度と限界

### 4.1 特定可能な要素

| 要素タイプ | A11y ツリー | DOM | 備考 |
|-----------|-------------|-----|------|
| **ボタン** | ◎ role=button, name | ◎ | 暗黙/明示ロール両対応 |
| **リンク** | ◎ role=link, name | ◎ | href 属性で判定 |
| **テキスト入力** | ◎ role=textbox | ◎ | type 属性で細分化 |
| **チェックボックス** | ◎ role=checkbox, checked | ◎ | 状態も取得可能 |
| **見出し** | ◎ role=heading, level | ◎ | h1-h6 レベル付き |
| **リスト** | ◎ role=list, listitem | ◎ | ネスト構造も保持 |
| **テーブル** | ◎ role=table, row, cell | ◎ | 構造情報完備 |
| **カスタム role** | ◎ ARIA role | ○ | ARIA 属性があれば |

### 4.2 特定困難・不可能な要素

| 要素タイプ | 制限 | 理由 | 回避策 |
|-----------|------|------|--------|
| **Canvas 内部** | × 不可 | ピクセルデータのみ | Vision モデル併用 |
| **WebGL** | × 不可 | GPU レンダリング | Vision モデル併用 |
| **aria-hidden="true"** | × 不可 | 意図的に除外 | DOM 直接アクセス |
| **display: none** | × 不可 | 非表示として除外 | CSS 変更後に再取得 |
| **クローズド Shadow DOM** | △ 困難 | JS からアクセス不可 | CDP で pierce 可能な場合あり |
| **クロスオリジン iframe** | △ 困難 | セキュリティ制限 | 別 CDP セッション必要 |
| **非セマンティック div** | △ 困難 | A11y ツリーに含まれない | DOM 検索で補完 |
| **背景画像** | × 不可 | DOM 要素ではない | - |

### 4.3 ブラウザ間の差異

| ブラウザ | A11y ツリー実装 | 備考 |
|----------|----------------|------|
| **Chrome/Edge** | ◎ 完全サポート | CDP 標準 |
| **Firefox** | △ 部分サポート | `getFullAXTree` 未実装 |
| **Safari** | △ 限定的 | WebKit 独自実装 |

> Firefox は `Accessibility.getFullAXTree` を CDP で実装しないが、WebDriver BiDi で将来対応予定

### 4.4 特定困難なケースの詳細

#### Canvas/WebGL

```
Canvas 要素はアクセシビリティ的に「フラットなビットマップ」であり、
内部の図形やテキストは A11y ツリーに反映されない。

回避策:
1. Canvas 上に ARIA ツリーを手動構築（非標準）
2. Vision モデルでスクリーンショット解析
3. Canvas の描画データを別途取得
```

#### Shadow DOM

```
Open Shadow DOM:
→ CDP で pierce: true オプションで走査可能
→ Playwright の CSS locator は自動で pierce

Closed Shadow DOM:
→ host.shadowRoot が null のため JS からアクセス不可
→ 自動化ツールでもアクセス困難
→ 誤検出（外部ラベルが内部要素を参照等）の原因に
```

#### クロスオリジン iframe

```
Same-Origin Policy により直接アクセス不可

CDP での対応:
1. 各 iframe に対して別 CDP セッションを確立
2. 各セッションで個別に A11y ツリーを取得
3. フロントエンドで統合（DevTools はこの方式）

Stagehand での対応:
- フレーム序数 + backendNodeId の複合 ID
- WeakMap でフレームごとのセッションを管理
```

---

## 5. 実践ガイド

### 5.1 基本的な使い方（Puppeteer）

```javascript
const puppeteer = require('puppeteer');

async function main() {
  const browser = await puppeteer.launch();
  const page = await browser.newPage();
  await page.goto('https://example.com');

  // CDP セッション取得
  const client = await page.createCDPSession();

  // Accessibility ドメイン有効化
  await client.send('Accessibility.enable');

  // 完全な A11y ツリーを取得
  const { nodes } = await client.send('Accessibility.getFullAXTree');

  // 特定のロール・名前で検索
  const loginButton = nodes.find(n =>
    n.role?.value === 'button' &&
    n.name?.value?.includes('ログイン')
  );

  if (loginButton) {
    // DOM ノードに変換してクリック
    const { node } = await client.send('DOM.describeNode', {
      backendNodeId: loginButton.backendDOMNodeId
    });

    // または Puppeteer の ARIA セレクタを使用
    await page.click('aria/ログイン[role="button"]');
  }

  await browser.close();
}
```

### 5.2 DOM 検索との組み合わせ

```javascript
async function hybridSearch(client, page) {
  // 1. まず A11y ツリーで検索
  const { nodes } = await client.send('Accessibility.queryAXTree', {
    accessibleName: '送信',
    role: 'button'
  });

  if (nodes.length > 0) {
    return nodes[0].backendDOMNodeId;
  }

  // 2. A11y で見つからない場合は DOM で検索
  const { root } = await client.send('DOM.getDocument');
  const { searchId, resultCount } = await client.send('DOM.performSearch', {
    query: '//button[contains(text(), "送信")]'
  });

  if (resultCount > 0) {
    const { nodeIds } = await client.send('DOM.getSearchResults', {
      searchId,
      fromIndex: 0,
      toIndex: 1
    });
    return nodeIds[0];
  }

  return null;
}
```

### 5.3 iframe 対応

```javascript
async function searchInIframes(page) {
  const frames = page.frames();

  for (let i = 0; i < frames.length; i++) {
    const frame = frames[i];

    // フレームごとに CDP セッションを作成
    // （Puppeteer では frame.createCDPSession() は未対応のため工夫が必要）

    try {
      const snapshot = await frame.evaluate(() => {
        // フレーム内で実行
        return document.body.innerHTML;
      });

      // または Playwright を使用
      // const client = await frame.context().newCDPSession(frame);
    } catch (e) {
      // クロスオリジンの場合はエラー
      console.log(`Frame ${i}: クロスオリジンのためスキップ`);
    }
  }
}
```

### 5.4 ベストプラクティス

1. **A11y 優先、DOM 補完**:
   - まず `Accessibility.queryAXTree` でセマンティック検索
   - 見つからない場合のみ `DOM.querySelector` / `performSearch`

2. **interestingOnly の使い分け**:
   - 通常は `true`（デフォルト）で十分
   - 装飾要素も含めたい場合のみ `false`

3. **backendNodeId の活用**:
   - A11y と DOM の橋渡しに不可欠
   - iframe 間では一意でないことに注意

4. **キャッシュ戦略**:
   - A11y ツリーは頻繁に変わらないためキャッシュ有効
   - SPA ではナビゲーション時に再取得

5. **フォールバック設計**:
   - Canvas/WebGL は Vision モデルで補完
   - クローズド Shadow DOM は諦めるか別手段

---

## 6. パフォーマンスと最適化

### 6.1 パフォーマンス特性

| 操作 | 所要時間（目安） | 備考 |
|------|-----------------|------|
| `Accessibility.enable` | 10-50ms | 初回のみ |
| `getFullAXTree` | 50-500ms | ページサイズに依存 |
| `getPartialAXTree` | 10-50ms | 部分取得は高速 |
| `queryAXTree` | 10-100ms | インデックスあり |
| `DOM.querySelector` | 1-10ms | 非常に高速 |
| `DOM.performSearch` | 10-100ms | XPath は遅め |

### 6.2 最適化テクニック

1. **部分取得の活用**:
   ```javascript
   // 全ツリーではなく部分ツリーを取得
   const { nodes } = await client.send('Accessibility.getPartialAXTree', {
     nodeId: targetNodeId,
     depth: 3  // 必要な深さのみ
   });
   ```

2. **depth パラメータ**:
   ```javascript
   // 浅い深さで取得（デフォルトは全ツリー）
   const { nodes } = await client.send('Accessibility.getFullAXTree', {
     depth: 5
   });
   ```

3. **遅延構築**:
   - DevTools と同様にツリーを遅延構築
   - 展開されたノードのみ子要素を取得

---

## 7. 制限事項と注意点

### 7.1 既知の制限まとめ

| 制限 | 影響 | 対策 |
|------|------|------|
| Canvas/WebGL | 内部要素不可 | Vision 併用 |
| aria-hidden | A11y ツリーに含まれない | DOM 直接アクセス |
| Closed Shadow DOM | アクセス不可 | 開発者に Open 化依頼 |
| クロスオリジン iframe | 直接アクセス不可 | 別セッション + 統合 |
| Firefox | getFullAXTree 未対応 | WebDriver BiDi 待ち |
| 非セマンティック要素 | A11y ツリーに含まれない | DOM 検索で補完 |

### 7.2 よくある問題と解決策

| 問題 | 原因 | 解決策 |
|------|------|--------|
| 要素が見つからない | aria-hidden または非表示 | DOM 直接検索 |
| backendNodeId が重複 | iframe 間で非一意 | フレーム ID と複合化 |
| A11y ツリーが空 | ページ未読み込み | `networkidle` 待機 |
| 検索が遅い | 大規模 DOM | depth 制限、部分取得 |

### 7.3 セキュリティ考慮事項

- **クロスオリジン**: Same-Origin Policy を尊重
- **Closed Shadow DOM**: 意図的なカプセル化を破らない
- **CDP アクセス**: デバッグモードでのみ有効

---

## 8. エコシステムと関連技術

### 8.1 関連ツール・ライブラリ

| ツール | 説明 | CDP 活用度 |
|--------|------|-----------|
| [Puppeteer](https://pptr.dev/) | Google 公式 Node.js ライブラリ | ◎ 直接使用 |
| [Playwright](https://playwright.dev/) | Microsoft 製、抽象化 API | ◎ 内部で使用 |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | AI エージェント向け MCP | ◎ A11y 中心 |
| [Stagehand](https://www.stagehand.dev/) | AI ブラウザ自動化 | ◎ CDP 直接 |
| [chrome-remote-interface](https://github.com/cyrus-and/chrome-remote-interface) | 低レベル CDP クライアント | ◎ 生 CDP |
| [chromedp](https://github.com/chromedp/chromedp) | Go 言語向け | ◎ CDP ラッパー |

### 8.2 代替技術との比較

| 技術 | 特徴 | CDP との関係 |
|------|------|-------------|
| **WebDriver** | W3C 標準、ブラウザ横断 | 別プロトコル |
| **WebDriver BiDi** | 次世代 WebDriver | CDP 互換目指す |
| **Selenium CDP** | Selenium 4 で CDP サポート | CDP ブリッジ |

### 8.3 統合パターン

```
┌─────────────────────────────────────────────────────────────┐
│                    統合アーキテクチャ                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  AI Agent (Claude/GPT)                                     │
│       │                                                    │
│       ├─── MCP Protocol ───→ Playwright MCP               │
│       │                           │                        │
│       │                           ▼                        │
│       │                      A11y Snapshot                 │
│       │                           │                        │
│       └─── Direct CDP ────→ Stagehand/Puppeteer           │
│                                   │                        │
│                                   ▼                        │
│                         Chrome DevTools Protocol           │
│                                   │                        │
│                    ┌──────────────┼──────────────┐        │
│                    ▼              ▼              ▼        │
│              Accessibility      DOM         Page/Network  │
│                                                            │
└─────────────────────────────────────────────────────────────┘
```

---

## 9. 今後の展望

### 9.1 WebDriver BiDi

- Firefox、Safari も対応予定
- CDP 互換の標準プロトコル
- `getFullAXTree` 相当の機能を提供予定

### 9.2 Accessibility Object Model (AOM)

- Shadow DOM 境界を超えた ARIA 参照
- `ElementInternals.ariaActiveDescendant` 等
- クローズド Shadow DOM の課題を部分的に解決

### 9.3 AI 自動化の進化

- MCP の標準化進展
- Vision + A11y のハイブリッドアプローチ
- 自己修復型セレクタの普及

---

## 10. まとめと推奨事項

### 10.1 総評

CDP の Accessibility + DOM ドメインは、AI ブラウザ自動化・E2E テストにおいて**最も信頼性の高い要素特定手段**を提供する。特に Accessibility ドメインはセマンティック情報を活用でき、DOM 構造の変更に強い。ただし、Canvas/WebGL、クローズド Shadow DOM、クロスオリジン iframe には本質的な限界があり、Vision モデルとの併用が推奨される。

### 10.2 推奨される使用シーン

| シーン | 推奨アプローチ |
|--------|---------------|
| **AI ブラウザ自動化** | A11y 優先 + DOM フォールバック |
| **E2E テスト開発** | Playwright getByRole() |
| **アクセシビリティ監査** | getFullAXTree + 検証ロジック |
| **スクレイピング** | DOM 優先 + A11y 補完 |

### 10.3 次のステップ

1. **即座に試せること**:
   ```bash
   npx puppeteer-core@latest --help
   # または
   npx playwright codegen --with-accessibility
   ```

2. **学習リソース**:
   - [CDP 公式ドキュメント](https://chromedevtools.github.io/devtools-protocol/)
   - [Puppeteer Accessibility API](https://pptr.dev/api/puppeteer.accessibility)
   - [Playwright Locators](https://playwright.dev/docs/locators)

3. **検証すべき項目**:
   - 対象サイトの Shadow DOM 使用状況
   - iframe のオリジン構成
   - Canvas/WebGL の有無

---

## 参考リソース

### 公式リソース

- [Chrome DevTools Protocol](https://chromedevtools.github.io/devtools-protocol/)
- [CDP Accessibility Domain](https://chromedevtools.github.io/devtools-protocol/tot/Accessibility/)
- [CDP DOM Domain](https://chromedevtools.github.io/devtools-protocol/tot/DOM/)
- [Puppeteer Documentation](https://pptr.dev/)
- [Playwright Documentation](https://playwright.dev/)

### 学習リソース

- [Full accessibility tree in Chrome DevTools](https://developer.chrome.com/blog/full-accessibility-tree)
- [Puppetaria: accessibility-first Puppeteer scripts](https://developer.chrome.com/blog/puppetaria/)
- [Introduction to Chrome DevTools Protocol](https://reflect.run/articles/introduction-to-chrome-devtools-protocol/)

---

## Sources

- [Chrome DevTools Protocol - Accessibility domain](https://chromedevtools.github.io/devtools-protocol/tot/Accessibility/)
- [Chrome DevTools Protocol - DOM domain](https://chromedevtools.github.io/devtools-protocol/tot/DOM/)
- [Full accessibility tree in Chrome DevTools](https://developer.chrome.com/blog/full-accessibility-tree)
- [Taming iframes: A Stagehand Update](https://www.browserbase.com/blog/taming-iframes-a-stagehand-update)
- [Why Stagehand Is Moving Beyond Playwright](https://www.browserbase.com/blog/stagehand-playwright-evolution-browser-automation)
- [Playwright MCP GitHub](https://github.com/microsoft/playwright-mcp)
- [Playwright MCP Comprehensive Guide 2025](https://medium.com/@bluudit/playwright-mcp-comprehensive-guide-to-ai-powered-browser-automation-in-2025-712c9fd6cffa)
- [Playwright-MCP Deep Dive](https://www.zstack-cloud.com/blog/playwright-mcp-deep-dive-the-perfect-combination-of-large-language-models-and-browser-automation/)
- [Puppeteer Accessibility API](https://pptr.dev/api/puppeteer.accessibility.snapshot)
- [Puppetaria: accessibility-first Puppeteer scripts](https://developer.chrome.com/blog/puppetaria/)
- [How Shadow DOM and accessibility are in conflict](https://alice.pages.igalia.com/blog/how-shadow-dom-and-accessibility-are-in-conflict/)
- [Closed Shadow DOM blocks accessibility testing](https://github.com/whatwg/dom/issues/1290)
- [The Accessibility Tree](https://web.dev/the-accessibility-tree/)
- [Selenium Chrome DevTools Protocol](https://applitools.com/blog/selenium-chrome-devtools-protocol-cdp-how-does-it-work/)
- [Understanding CDP: The Hidden Hero Behind browser-use](https://supercodepower.com/en/chrome-devtools-protocol/)
