---
prompt: "shadow domについて調べて"
date: 2026-01-20 21:45
skill: research/explore
skill_version: v1.2.0
skill_hash: e2bbc82
model: claude-opus-4-5-20251101
tags:
  - dev-workflow/browser-automation
  - reference/web-api
hearing:
  - question: "Shadow DOMについて、特に知りたい観点はありますか？"
    answer: "基本概念・入門、ブラウザ自動化観点"
---

# Shadow DOM 調査レポート

## 概要

**Shadow DOM** は Web Components の一部で、DOM ツリーにカプセル化された「シャドウ」DOM ツリーを要素にアタッチできる Web 標準技術。コンポーネントの内部実装を外部の JavaScript や CSS から隔離し、再利用可能なコンポーネントを構築するための基盤を提供する。ネイティブ HTML 要素（`<video>`, `<details>` など）も内部で Shadow DOM を使用している。

## 主な特徴

### 基本概念

- **カプセル化**: グローバルな CSS/JS から内部を隔離
- **スコープ付き CSS**: スタイルが漏れ出さず、外部スタイルも侵入しない
- **シンプルな CSS**: 名前衝突を気にせず、シンプルなセレクタを使用可能
- **コンポジション**: `<slot>` 要素でコンテンツの挿入ポイントを定義

### 作成方法

```javascript
// Shadow DOM を作成
const shadowRoot = element.attachShadow({ mode: 'open' });

// 内部 DOM を構築
shadowRoot.innerHTML = `
  <style>
    .container { color: blue; }
  </style>
  <div class="container">
    <slot></slot>
  </div>
`;
```

### Open vs Closed モード

| 項目 | Open | Closed |
|------|------|--------|
| `elem.shadowRoot` | アクセス可能 | `null` を返す |
| 外部からの操作 | 可能 | 不可（内部参照のみ） |
| デバッグ | 容易 | 困難 |
| 用途 | 一般的なコンポーネント | 高度なカプセル化が必要な場合 |
| 推奨 | ◎ 推奨 | 特別な理由がある場合のみ |

> **注意**: Closed モードはセキュリティ機能ではない。`attachShadow` のオーバーライドなどで回避可能。

### アタッチ可能な要素

Shadow DOM をアタッチできる要素は限定されている：

- **Custom Elements**（任意のカスタム要素）
- **標準要素**: `article`, `aside`, `blockquote`, `body`, `div`, `footer`, `h1-h6`, `header`, `main`, `nav`, `p`, `section`, `span`
- **不可**: `<img>`, `<input>` など

## ブラウザ自動化での扱い

### Playwright

```javascript
// CSS セレクタは自動で Shadow DOM を pierce する
await page.locator('div.shadow-content').click();

// 明示的な pierce セレクタ
await page.locator('pierce/div.shadow-content').click();

// >>> コンビネータでネスト Shadow DOM を走査
await page.locator('host-element >>> nested-element >>> target').click();
```

**制限**:
- XPath は Shadow DOM を pierce **しない**
- **Closed Shadow DOM は操作不可**

### Puppeteer

```javascript
// query-selector-shadow-dom ライブラリを使用
const { querySelectorAllDeep } = require('query-selector-shadow-dom');

// または CDP でアクセス
const shadowRoot = await page.evaluateHandle(
  el => el.shadowRoot,
  element
);
```

### 自動化ツール対応まとめ

| ツール | Open Shadow DOM | Closed Shadow DOM |
|--------|-----------------|-------------------|
| **Playwright** | ◎ 自動 pierce | × 不可 |
| **Puppeteer** | ○ 対応 | × 不可 |
| **Selenium** | △ 要 JS | × 不可 |
| **testRigor** | ○ 対応 | ○ 独自対応 |

## ユースケース

- **UI コンポーネントライブラリ**: スタイル衝突を防ぐカプセル化
- **サードパーティ埋め込み**: ホストページの影響を受けない独立コンポーネント
- **デザインシステム**: 一貫したスタイルの保証
- **ブラウザ内蔵要素**: `<video>`, `<audio>`, `<details>` 等のネイティブ UI

## 公式リソース

- [MDN: Using shadow DOM](https://developer.mozilla.org/en-US/docs/Web/API/Web_components/Using_shadow_DOM)
- [MDN: Element.attachShadow()](https://developer.mozilla.org/en-US/docs/Web/API/Element/attachShadow)
- [web.dev: Shadow DOM v1](https://web.dev/shadowdom-v1/)
- [Lit Documentation](https://lit.dev/docs/components/shadow-dom/)

## 関連技術・代替案

- **Custom Elements**: Shadow DOM と組み合わせて Web Components を構成
- **HTML Templates** (`<template>`): 再利用可能なマークアップ
- **CSS Modules / CSS-in-JS**: Shadow DOM 以外のスタイルカプセル化手法
- **iframe**: より強力な分離だがオーバーヘッド大

## Sources

- [Using shadow DOM - MDN](https://developer.mozilla.org/en-US/docs/Web/API/Web_components/Using_shadow_DOM)
- [Shadow DOM - javascript.info](https://javascript.info/shadow-dom)
- [Web Components: Working With Shadow DOM - Smashing Magazine](https://www.smashingmagazine.com/2025/07/web-components-working-with-shadow-dom/)
- [Shadow DOM v1 - web.dev](https://web.dev/shadowdom-v1/)
- [Shadow DOM: Open vs Closed - Medium](https://medium.com/@sudheer.gowrigari/shadow-dom-unveiling-the-mysteries-of-open-vs-closed-97d0316c043b)
- [Playwright Locators Documentation](https://playwright.dev/docs/locators)
- [Playwright's Playbook: Conquering ShadowDOM - Medium](https://medium.com/helpshift-engineering/playwrights-playbook-conquering-shadowdom-elements-with-ease-35b65bfb8008)
- [query-selector-shadow-dom - GitHub](https://github.com/webdriverio/query-selector-shadow-dom)
