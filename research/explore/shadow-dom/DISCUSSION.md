# Discussion: Shadow DOM

このファイルは追加調査・議論・フォローアップ用です。

## 追加調査候補

### 1. Closed Shadow DOM の自動化対策
- testRigor の独自対応方法
- CDP レベルでの pierce 可能性

### 2. アクセシビリティとの関係
- Shadow DOM 内要素の A11y ツリーへの露出
- ARIA 属性の Shadow 境界越え

### 3. パフォーマンス影響
- Shadow DOM のレンダリングコスト
- 大量コンポーネント時の影響

## 関連レポート

- [cdp-accessibility-dom-element-identification](../../deep-dive/cdp-accessibility-dom-element-identification/REPORT.md): CDP での要素特定詳細

## メモ

### Closed Shadow DOM を避けるべき理由

1. デバッグが困難
2. 自動化テストが不可能
3. セキュリティ上の利点はない（回避可能）
4. ユーザーの柔軟性を奪う

> "Almost always use open mode shadow DOMs because they make it possible for both the component author and user to change things how they want."
