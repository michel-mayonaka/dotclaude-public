---
prompt: ""
date: 2026-01-17 14:42
skill: unknown
skill_hash: ""
tags:
  - ai-tools/cursor
hearing: []
---

# Cursor Composer モデル 詳細調査

## 概要

Cursor Composerは、Cursorが2025年10月29日にリリースした初の自社開発AIコーディングモデル。低レイテンシのエージェント型コーディングに最適化され、「4倍高速」を謳う。

## 基本情報

| 項目 | 内容 |
|------|------|
| リリース | 2025年10月29日 |
| アーキテクチャ | Mixture of Experts (MoE) |
| ベースモデル | GLM 4.6（中国オープンソースモデル） |
| トレーニング | 強化学習（RL）、PyTorch + Ray |
| 利用環境 | Cursor IDE のみ（API非公開） |

## アーキテクチャ詳細

### Mixture of Experts (MoE)
- 特化した「専門家」サブモデルにタスクをルーティング
- 密集型トランスフォーマーのスケーリングコストを削減
- 長文脈の生成と理解に対応

### トレーニング手法
- **非同期強化学習**インフラ（PyTorch + Ray）
- 数千のNVIDIA GPUへスケーリング
- 低精度ネイティブトレーニング（MXFP8 MoE カーネル）
- 量子化後処理不要で推論高速化

### トレーニング環境
- 数十万の並列サンドボックス環境で訓練
- 静的データセットや合成ベンチマークではなく、実際のSEタスクで学習
- ファイル読取、セマンティック検索、ターミナルコマンド実行などのツールにアクセス

## 速度性能

### 公式発表値

| 指標 | 数値 |
|------|------|
| トークン生成速度 | 250 tokens/秒 |
| 同等モデル比 | 4倍高速 |
| 高速推論モデル比 | 2倍高速 |
| タスク完了時間 | 大半が30秒以内 |
| 初回トークン応答 | 1秒未満 |

### 他モデルとの速度比較

| モデル | トークン速度 |
|--------|-------------|
| SWE-1.5 (Windsurf) | ~950 tokens/秒 |
| **Composer-1** | **~250 tokens/秒** |
| Claude Haiku 4.5 | ~140 tokens/秒 |
| Claude 4.5 Sonnet | ~63 tokens/秒 |

**注意**: SWE-1.5はComposerの約4倍の速度だが、Composerは「速度と品質のバランス」を重視。

### 実測レイテンシ

| 項目 | Composer 1 | Claude 4.5 |
|------|-----------|------------|
| 初回トークン | 1秒未満 | 1.80秒 |
| 体感 | 即座に応答開始 | 2-3秒の待機後に開始 |

## ベンチマーク・性能評価

### 公式ベンチマーク（Cursor Bench）

| 性能クラス | モデル例 |
|-----------|---------|
| Best Frontier | GPT-5、Claude Sonnet 4.5 |
| Mid Frontier | **Composer-1**、Claude Haiku 4.5、Gemini Flash 2.5 |

**Composerの位置づけ**: Mid Frontierクラス。GPT-5やClaude Sonnet 4.5には及ばないが、速度で優位。

### SWE-bench Verified

**Composerの公開スコア: なし**

| モデル | SWE-bench Verified |
|--------|-------------------|
| Claude 4.5 | 77.2% |
| SWE-1.5 | SWE-Bench Proで検証済み |
| Composer-1 | 独立検証なし |

### ベンチマーク透明性の問題

- **Cursor Bench**: 非公開、内部専用
- **HumanEval/MBPP**: 未公表
- **Codeforces**: 未公表

> "Cursor is an outlier in sharing so little when proposing a new benchmark while also not showing performance in the industry standard benchmarks" - Hacker News

### 実際のテスト結果

| 項目 | Composer-1 | SWE-1.5 |
|------|-----------|---------|
| ビルド到達時間 | ~25分 | ~45分 |
| トークン消費 | ~40-50K | ~55-65K |
| コスト | ~$0.15-0.25 | ~$0.50-0.60 |
| デバッグループ回数 | ~6回 | ~3回 |
| コード構造 | - | よりモジュラー |

## 価格設定

### Cursor サブスクリプション

| プラン | 月額 | 特徴 |
|--------|------|------|
| Hobby（無料） | $0 | 制限付きアクセス |
| Pro | $20 | Composer利用可、無制限タブ補完 |
| Pro+ | $60 | プレミアムモデル追加使用量 |
| Ultra | $200 | 最大使用量 |
| Business | $40/user | チーム向け |

### トークンコスト
- **基本レート**: $1.25 / 100万トークン（input/output）
- **実効レート**: ~$0.30-0.60 / 100万トークン（プランによる）
- **典型的リクエスト**: 10K input + 5K output = ~$0.02
- **日常ユーザー月額**: $60-100

### 2025年6月の価格改定
- リクエストキャップ → 月間使用クレジットプールに変更
- Pro: $20分の非Autoモデル使用量 + 無制限Auto
- プール超過時: Autoに切替えまたはAPI価格でオーバージ

## 制限事項・弱点

### 知能・精度
- GPT-5やClaude Sonnet 4.5には精度で劣る
- 複雑なアーキテクチャ問題には不向き
- 指示への追従がClaude比で不正確
- 長時間のバックグラウンドタスクには不適

### プラットフォームロックイン
- **Cursor IDEでのみ利用可能**
- 公開API なし
- CI/CDパイプラインへの統合困難
- 外部ワークフローへのポータビリティなし

### コード品質
- UI生成はSonnet 4.5が明らかに優位
- 大規模UI改修では「動くが粗い」出力
- 重要な詳細を見落とすことがある

### 大規模コードベース
- 10,000行以上のコードベースで苦戦
- 複雑なマルチファイルリファクタでコンテキスト維持が不完全

### セキュリティ・透明性
- クローズドソースモデル
- オンプレミスデプロイ不可
- 完全なコード分離が必要な組織には不向き
- トレーニングデータの詳細未公開

### UI/UX
- Cursor 2.0のインターフェースが「雑然としている」
- 新しいワークフロー設定に時間がかかる
- OpenAI/Anthropicモデル使用時は自律性が低下

## 推奨ユースケース

### Composer向き
- 高速イテレーション
- ルーティン編集
- インクリメンタルな変更
- プロトタイピング
- デバッグループ

### Composer不向き（他モデル推奨）
- 深いアーキテクチャ決定 → GPT-5、Claude Sonnet 4.5
- プロダクションリファクタリング → Claude 4.5
- 大規模コンテキストリファクタ → Gemini 2.5 Pro
- UI生成 → Claude Sonnet 4.5

## 他モデルとの比較まとめ

| 観点 | Composer-1 | Claude 4.5 | SWE-1.5 |
|------|-----------|------------|---------|
| 速度 | ◎ 250 tok/s | △ 63 tok/s | ◎ 950 tok/s |
| 精度 | ○ | ◎ | ○ |
| ベンチマーク透明性 | × | ◎ | ○ |
| API公開 | × | ◎ | × |
| 価格 | ○ | △ | ○ |
| エコシステム | Cursor専用 | 汎用 | Windsurf専用 |

## 結論

**Composerの強み**:
- 速度とレイテンシの最適化
- 高速イテレーション向け
- Cursor統合環境での生産性

**Composerの課題**:
- 独立ベンチマーク未公開
- プラットフォームロックイン
- 複雑なタスクではフロンティアモデルに劣る

**推奨**: 高速イテレーションにはComposer、精度重視にはClaude/GPT-5を使い分けるのが現実的。

## Sources

- [Composer: Building a fast frontier model with RL | Cursor](https://cursor.com/blog/composer)
- [Introducing Cursor 2.0 and Composer | Cursor](https://cursor.com/blog/2-0)
- [Composer-1 vs SWE-1.5: Performance, Pricing, and Lock-In Explained | Inkeep](https://inkeep.com/blog/composer-vs-swe)
- [Cursor Composer vs Windsurf SWE 1.5 | Composio](https://composio.dev/blog/cursor-composer-vs-swe-1-5)
- [Composer: A Fast New AI Coding Model by Cursor | Medium](https://medium.com/@leucopsis/composer-a-fast-new-ai-coding-model-by-cursor-e1a023614c07)
- [Composer: Building a fast frontier model with RL | Hacker News](https://news.ycombinator.com/item?id=45748725)
- [How Much Does Cursor Composer Cost? | CometAPI](https://www.cometapi.com/how-much-does-cursor-composer-cost/)
- [Tokens & Pricing | Cursor Learn](https://cursor.com/learn/tokens-pricing)
- [Testing Cursor Composer | Shuttle](https://www.shuttle.dev/blog/2025/11/05/cursor-composer-hands-on)
- [Models | Cursor Docs](https://cursor.com/docs/models)
