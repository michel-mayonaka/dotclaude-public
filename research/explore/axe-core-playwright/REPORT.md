---
prompt: "axe-core/playwrightの概要調査をお願い"
date: 2026-01-20
skill: research/explore
skill_version: v1.2.0
skill_hash: e2bbc82
model: claude-opus-4-5-20251101
tags:
  - testing/accessibility
  - testing/e2e
  - dev-workflow/ci-cd
hearing: []
---

# @axe-core/playwright 概要調査レポート

## エグゼクティブサマリー

**@axe-core/playwright** は、Deque Systems が提供する公式のアクセシビリティテスト統合パッケージ。Playwright と axe-core エンジンを組み合わせ、自動化されたアクセシビリティテストを実現する。

**特徴的なポイント**:
- WCAG 2.0/2.1/2.2 の A, AA, AAA レベルに対応
- 自動テストで約50%のWCAG問題を検出可能
- Chromium, Firefox, WebKit 全ブラウザ対応
- チェーン可能な AxeBuilder API

---

## 1. @axe-core/playwright とは

### 1.1 基本概念

Playwright E2Eテストフレームワークに axe-core アクセシビリティエンジンを統合するための公式パッケージ。ページの DOM を解析し、WCAG 準拠違反を自動検出する。

**検出可能な問題例**:
- 色のコントラスト不足
- 画像の alt 属性欠落
- フォーム要素のラベル欠落
- 重複した ID
- キーボードアクセシビリティの問題

### 1.2 類似パッケージとの比較

| パッケージ | メンテナー | API スタイル | 特徴 |
|-----------|-----------|-------------|------|
| **@axe-core/playwright** | Deque Labs (公式) | チェーン可能な AxeBuilder | 標準的な axe-core オプション |
| **axe-playwright** | コミュニティ | injectAxe/checkA11y 関数 | 詳細レポート機能、impact フィルタリング |

**推奨**: 公式の `@axe-core/playwright` を使用（メンテナンス継続性の観点から）

### 1.3 バージョニング

SemVer に従わず、**axe-core のメジャー・マイナーバージョンに連動**。例：パッケージ v4.7.2 → axe-core v4.7.x を使用。

---

## 2. インストールと基本使用法

### 2.1 インストール

```bash
npm install @axe-core/playwright --save-dev
```

### 2.2 基本的なテスト

```javascript
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test('アクセシビリティ違反がないこと', async ({ page }) => {
  await page.goto('https://your-site.com/');

  const accessibilityScanResults = await new AxeBuilder({ page }).analyze();

  expect(accessibilityScanResults.violations).toEqual([]);
});
```

### 2.3 WCAG 準拠テスト

```javascript
test('WCAG 2.1 AA 準拠', async ({ page }) => {
  await page.goto('https://your-site.com/');

  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
    .analyze();

  expect(results.violations).toEqual([]);
});
```

---

## 3. AxeBuilder API

### 3.1 主要メソッド一覧

| メソッド | 説明 | 例 |
|---------|------|-----|
| `analyze()` | 解析を実行し結果を返す | `await new AxeBuilder({ page }).analyze()` |
| `withTags(tags)` | 特定のWCAGタグでフィルタ | `.withTags(['wcag2aa'])` |
| `withRules(rules)` | 特定ルールのみ実行 | `.withRules(['color-contrast'])` |
| `disableRules(rules)` | 特定ルールを無効化 | `.disableRules(['color-contrast'])` |
| `include(selector)` | 解析対象を限定 | `.include('#main-content')` |
| `exclude(selector)` | 解析対象から除外 | `.exclude('#known-issue')` |
| `options(opts)` | axe.run オプションを指定 | `.options({ reporter: 'v2' })` |
| `setLegacyMode(bool)` | レガシーモードを設定 | `.setLegacyMode(true)` |

### 3.2 WCAG タグ一覧

| タグ | 説明 |
|-----|------|
| `wcag2a` | WCAG 2.0 Level A |
| `wcag2aa` | WCAG 2.0 Level AA |
| `wcag2aaa` | WCAG 2.0 Level AAA |
| `wcag21a` | WCAG 2.1 Level A |
| `wcag21aa` | WCAG 2.1 Level AA |
| `wcag22aa` | WCAG 2.2 Level AA |
| `best-practice` | ベストプラクティス（WCAG必須ではない） |

### 3.3 主要ルール例

| ルールID | 説明 | 関連WCAG |
|---------|------|----------|
| `color-contrast` | 色のコントラスト比 | 1.4.3 |
| `image-alt` | 画像の代替テキスト | 1.1.1 |
| `label` | フォームのラベル | 1.3.1, 4.1.2 |
| `link-name` | リンクの名前 | 2.4.4, 4.1.2 |
| `button-name` | ボタンの名前 | 4.1.2 |
| `html-has-lang` | html要素のlang属性 | 3.1.1 |

---

## 4. 実践パターン

### 4.1 再利用可能なフィクスチャ

```javascript
// fixtures.ts
import { test as base } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

export const test = base.extend({
  makeAxeBuilder: async ({ page }, use) => {
    const makeAxeBuilder = () => new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
      .exclude('#known-issue-element');
    await use(makeAxeBuilder);
  }
});

// test.spec.ts
import { test } from './fixtures';

test('ホームページのa11yチェック', async ({ page, makeAxeBuilder }) => {
  await page.goto('/');
  const results = await makeAxeBuilder().analyze();
  expect(results.violations).toEqual([]);
});
```

### 4.2 既知の問題への対処

```javascript
// 方法1: 特定要素を除外
const results = await new AxeBuilder({ page })
  .exclude('#legacy-component')
  .analyze();

// 方法2: 特定ルールを無効化
const results = await new AxeBuilder({ page })
  .disableRules(['color-contrast'])
  .analyze();
```

### 4.3 タイミング問題への対処

CSS トランジションやアニメーションがある場合、DOM 準備完了後に待機が必要：

```javascript
test('アニメーション後のa11yチェック', async ({ page }) => {
  await page.goto('/');
  await page.waitForTimeout(2000); // アニメーション完了を待機

  const results = await new AxeBuilder({ page }).analyze();
  expect(results.violations).toEqual([]);
});
```

---

## 5. CI/CD 統合

### 5.1 GitHub Actions 設定例

```yaml
name: Accessibility Tests
on: [push, pull_request]

jobs:
  a11y-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'

      - run: npm ci
      - run: npx playwright install --with-deps
      - run: npx playwright test --project=a11y

      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: playwright-report
          path: playwright-report/
```

### 5.2 CI 統合のベストプラクティス

1. **段階的導入**: `skipFailures` や impact フィルタリングで既存アプリに段階導入
2. **キャッシュ活用**: ブラウザバイナリと依存関係をキャッシュ
3. **レポート保存**: 失敗時に HTML レポートをアーティファクトとして保存
4. **並列実行**: Playwright のシャーディング機能を活用

---

## 6. 制限事項と注意点

### 6.1 自動テストの限界

- **検出率**: 自動テストで検出可能な問題は約50%
- **手動テスト必須**: スクリーンリーダー操作、キーボード操作の実際の体験
- **ユーザーテスト**: 障害を持つユーザーによる実際のテスト

### 6.2 技術的制限

| 制限 | 説明 |
|-----|------|
| JSDOM 非対応 | color-contrast ルールは JSDOM で動作しない |
| クロスオリジン | setLegacyMode(true) で回避可能だが制限あり |
| 動的コンテンツ | DOM 変更後は再度 analyze() が必要 |

---

## 7. まとめ

### 推奨アプローチ

1. **基本設定**: WCAG 2.1 AA (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`) をベースライン
2. **CI 統合**: PR ごとにアクセシビリティテストを自動実行
3. **段階的改善**: 既存問題は exclude/disableRules で一時対処、計画的に修正
4. **手動テスト併用**: 自動テストは補助、最終確認は手動で

### 関連リソース

- [Playwright 公式: Accessibility Testing](https://playwright.dev/docs/accessibility-testing)
- [npm: @axe-core/playwright](https://www.npmjs.com/package/@axe-core/playwright)
- [GitHub: dequelabs/axe-core-npm](https://github.com/dequelabs/axe-core-npm)
- [Deque: axe-core API ドキュメント](https://www.deque.com/axe/core-documentation/api-documentation/)
- [axe-core ルール一覧](https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md)
