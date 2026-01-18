---
prompt: ""
date: 2026-01-17 14:42
skill: unknown
skill_hash: ""
tags:
  - claude-code/think
hearing: []
---

# Claude Code Think機能 詳細調査

## 概要

Claude Codeには「think」「megathink」「ultrathink」という3段階の思考モードがあり、複雑な問題に対してより深い推論を行わせることができる。これはClaude Code専用の機能であり、Web版やAPIでは動作しない。

## 基本情報

| 項目 | 内容 |
|------|------|
| 対象 | Claude Code（CLI）のみ |
| 内部コードネーム | tengu（天狗） |
| 対応モデル | Claude 4モデル、Claude 3.7 Sonnet |
| デフォルト状態 | Sonnet 4.5/Opus 4.5は有効、他は無効 |

## 3段階の思考レベル

### トークン配分

| レベル | トークン数 | 用途 |
|--------|-----------|------|
| think | 4,000 | ルーティンデバッグ、基本リファクタ |
| megathink | 10,000 | アーキテクチャ決定、API統合 |
| ultrathink | 31,999 | 複雑な移行、新パターン設計 |

### トリガーフレーズ

#### ultrathink（31,999トークン）
- `ultrathink`
- `think harder`
- `think intensely`
- `think longer`
- `think really hard`
- `think super hard`
- `think very hard`

#### megathink（10,000トークン）
- `megathink`
- `think about it`
- `think a lot`
- `think deeply`
- `think hard`
- `think more`

#### think（4,000トークン）
- `think`

**注意**: 公式ドキュメントでは`ultrathink`のみが正式にサポートされており、「think」「think hard」などは通常のプロンプト指示として解釈され、**トークン配分は行われない**と記載されている。実装との差異がある可能性あり。

## 実装詳細

### ソースコード（難読化JavaScript）

Simon Willisonによる解析結果:

```javascript
let B = W.message.content.toLowerCase();
if (
  B.includes("think harder") ||
  B.includes("think intensely") ||
  B.includes("think longer") ||
  B.includes("think really hard") ||
  B.includes("think super hard") ||
  B.includes("think very hard") ||
  B.includes("ultrathink")
)
  return (
    l1("tengu_thinking", { tokenCount: 31999, messageId: Z, provider: G }),
    31999
  );
if (
  B.includes("think about it") ||
  B.includes("think a lot") ||
  B.includes("think deeply") ||
  B.includes("think hard") ||
  B.includes("think more") ||
  B.includes("megathink")
)
  return (
    l1("tengu_thinking", { tokenCount: 1e4, messageId: Z, provider: G }),
    1e4
  );
if (B.includes("think"))
  return (
    l1("tengu_thinking", { tokenCount: 4000, messageId: Z, provider: G }),
    4000
  );
```

### 検出方式
- 大文字小文字を区別しない（`toLowerCase()`）
- 文字列の部分一致（`includes()`）
- プロンプト内のどこに含まれていても検出

## Extended Thinkingとの関係

### Extended Thinking（拡張思考）
- **タイミング**: 応答生成**前**に深く考察・計画立案
- **目的**: 問題を分解し、複数のアプローチを検討
- Claude 3.7 Sonnet以降、Claude 4モデルで利用可能

### Think Tool（思考ツール）
- **タイミング**: 応答生成**中**に思考ステップを挿入
- **目的**: ツール呼び出し結果を分析、次のアクションを決定
- 複雑なツールチェーンで特に有効

### Claude Codeのthink/ultrathink
- Extended Thinkingのトークン予算を制御するキーワード
- Claude Code専用の前処理機能

## 有効化方法

### 1. ショートカットキー
- macOS: `Option+T`
- Windows/Linux: `Alt+T`

### 2. グローバル設定
```bash
/config  # thinking modeをtoggle
```
設定は `~/.claude/settings.json` の `alwaysThinkingEnabled` に保存

### 3. 環境変数
```bash
export MAX_THINKING_TOKENS=1024
```
- 設定時は全リクエストに適用
- ultrathinkキーワードより優先

### 4. 単発リクエスト
```bash
> ultrathink: design a caching layer for our API
```

## 思考出力の確認

```bash
Ctrl+O  # verboseモードをtoggle
```
内部推論が**グレーのイタリック体**で表示される

## コスト

### トークン価格

| モデル | 入力（/100万） | 出力（/100万） |
|--------|---------------|---------------|
| Haiku 4.5 | $1 | $5 |
| Sonnet 4.5 | $3 | $15 |
| Opus 4.5 | $5 | $25 |

### 重要な注意点
- **思考トークンは出力トークンとして課金される**
- ultrathink（31,999トークン）を使うと、Sonnetで約$0.48の追加コスト
- 思考トークンはコンテキストウィンドウにもカウント

### コスト最適化
- `/cost` コマンドでトークン使用量を確認
- `/compact` でコンテキストコストを管理
- `/model` でタスク複雑度に応じてモデルを切り替え

## パフォーマンス効果

### τ-Benchでの検証結果
| ドメイン | ベースライン | Think Tool適用後 | 改善率 |
|----------|-------------|-----------------|--------|
| 航空 | 0.370 | 0.570 | +54% |
| 小売 | - | 0.812 | - |

### SWE-bench
- 平均1.6%の改善
- 一貫性（複数試行での成功率）向上に特に効果的

### Opus 4.5の効率
- 中程度のthinkingでSonnet 4.5と同等のSWE-bench結果を**76%少ないトークン**で達成
- 最大thinkingでSonnet 4.5を4.3ポイント上回り、**48%少ないトークン**

## ベストプラクティス

### 使い分けの目安

| タスク | 推奨レベル | 理由 |
|--------|-----------|------|
| 単純なバグ修正 | OFF / think | 過剰な思考は不要 |
| コードデバッグ | think | 基本的な推論で十分 |
| API統合 | megathink | 複数の選択肢を検討 |
| アーキテクチャ設計 | ultrathink | 深い分析が必要 |
| クリエイティブライティング | OFF | 思考が逆効果 |

### 推奨ワークフロー

```
1. EXPLORE → ファイルを読ませる（コードは書かせない）
2. PLAN → "ultrathink. Analyse this and propose a plan. Don't code yet."
3. IMPLEMENT → 計画に基づいて実装
```

### 注意点
- 「人間が考えすぎると悪化するタスク」ではClaudeも同様
- 段階的にエスカレート: think → megathink → ultrathink
- ultrathinkの乱用はコスト増大と効率低下を招く

## 制限事項

### 動作環境
- **Claude Code CLI専用**
- Web版（claude.ai）では動作しない
- API直接呼び出しでは動作しない（明示的なパラメータ指定が必要）

### 技術的制限
- `MAX_THINKING_TOKENS`設定時はultrathinkキーワードが無効
- temperature、top_p、top_kの変更と併用不可
- 応答のpre-fillと併用不可
- 最小予算は1,024トークン

## Interleaved Thinking（Claude 4）

### 概要
Claude 4モデルはツール呼び出し間で思考を行う「Interleaved Thinking」をサポート。

### 有効化
```
beta header: interleaved-thinking-2025-05-14
```

### 機能
- ツール結果を受け取った後に推論
- 複数のツール呼び出しを推論ステップで連結
- 中間結果に基づく精緻な判断

## 技術的な仕組み（補足）

### APIリクエストへの反映

think機能は**リクエスト数を増やすのではなく、1リクエスト内のExtended Thinkingトークン予算を設定**する仕組み。

```json
{
  "model": "claude-sonnet-4-5-20241022",
  "max_tokens": 16000,
  "thinking": {
    "type": "enabled",
    "budget_tokens": 31999  // ← ultrathinkならこの値
  },
  "messages": [...]
}
```

### トークン予算は「上限」

- 設定値は**最大値（budget）**であり、必ず使い切るわけではない
- Claudeは必要に応じて思考トークンを消費
- 簡単な問題なら早めに切り上げ、複雑な問題なら上限近くまで使用

| シナリオ | ultrathink (上限32K) での実消費目安 |
|----------|-----------------------------------|
| 単純な質問 | 数百〜数千トークン |
| 中程度の分析 | 5,000〜15,000トークン |
| 複雑なアーキテクチャ | 20,000〜31,999トークン |

### キーワードの二重効果

`ultrathink`キーワードには2つの効果がある:

1. **技術的**: トークン予算を31,999に設定
2. **意味的**: 「深く考えて」というシグナルとしてClaudeが解釈

> "ultrathink both allocates the thinking budget AND semantically signals to Claude to reason more thoroughly"

そのため、単純な問題でも`ultrathink`と書くと**多めに思考する傾向**がある。

### キーワード検出の注意点

**部分一致で強制的に発動**するため、意図せず有効になるケースがある:

```bash
# 意図せずultrathinkが発動（31,999トークン）
claude -p "I don't think harder about this is needed"
#               ^^^^^^^^^^^^^ ← 検出される

# 意図せずthinkが発動（4,000トークン）
claude -p "What do you think about this code?"
#                    ^^^^^ ← 検出される
```

日常会話で「think」は頻出するため、**意図せず予算が設定されている**ケースは多い。

### MAX_THINKING_TOKENS との優先順位

| 設定 | 動作 |
|------|------|
| 環境変数なし + キーワード | キーワードに応じた値を使用 |
| 環境変数あり | **常に環境変数の値が優先**（キーワード無視） |
| 両方なし | thinkingなし or 設定のデフォルト |

環境変数は「上書き」というより「ロック」。キーワード検出をバイパスしたい場合:

```bash
# 予算だけ確保、意味的シグナルなし
export MAX_THINKING_TOKENS=31999
claude -p "この関数を分析して"  # ← ultrathinkと書かない
```

### claude -p での使い方

```bash
# ultrathink
claude -p "ultrathink. このコードのアーキテクチャを分析して"

# megathink
claude -p "think harder. このバグの原因を調査して"

# think
claude -p "think. この関数をリファクタして"

# パイプでも動作
cat complex_code.py | claude -p "ultrathink. このコードの問題点を分析して"
```

## エージェントモードでのコスト影響

### ループごとの思考トークン

エージェントモードでは**各APIコールで思考トークンが発生**するため、コストが積み上がる。

```
指示 → 思考 → ツール呼び出し → 結果確認 → 思考 → ツール呼び出し → ... → 最終応答
```

1回の指示で**5〜20回のAPIコール**は普通。

### ultrathinkのコスト試算

#### 1リクエストあたり（31,999トークン使い切り時）

| モデル | 出力単価 | ultrathink 1回 |
|--------|---------|---------------|
| Sonnet 4.5 | $15/1M | ~$0.48 |
| Opus 4.5 | $25/1M | ~$0.80 |

#### エージェントループでの累積

**Sonnet 4.5:**

| ループ回数 | 思考トークン | 思考コストのみ |
|-----------|-------------|---------------|
| 5回 | 160,000 | ~$2.40 |
| 10回 | 320,000 | ~$4.80 |
| 20回 | 640,000 | ~$9.60 |

**Opus 4.5:**

| ループ回数 | 思考トークン | 思考コストのみ |
|-----------|-------------|---------------|
| 5回 | 160,000 | ~$4.00 |
| 10回 | 320,000 | ~$8.00 |
| 20回 | 640,000 | ~$16.00 |

### Sonnet vs Opus: 複雑なタスクでの比較

複雑なタスクでは**Opus 4.5の方がトータルで有利**になるケースが多い。

#### 公式ベンチマーク結果

| 指標 | Opus 4.5 vs Sonnet 4.5 |
|------|------------------------|
| SWE-bench Verified | +4.3ポイント上回る |
| 消費トークン | **48%〜76%少ない** |

#### なぜOpusが有利か

1. **ループ回数が少ない**: 一発で正解に近づく
2. **トータルコストが下がる**: 単価は高いがループ減で相殺

```
Sonnet: 指示 → 試行 → 失敗 → 再試行 → 失敗 → 再試行 → 成功（6ループ）
Opus:   指示 → 試行 → 成功（2ループ）
```

#### 試算例

| モデル | ループ | 思考トークン | 思考コスト |
|--------|--------|-------------|-----------|
| Sonnet | 10回 | 320,000 | $4.80 |
| Opus | 4回 | 128,000 | **$3.20** |

### モデル選択の目安

| タスク | 推奨 |
|--------|------|
| 単純な修正・軽い作業 | Sonnet（単価安い） |
| 複雑なアーキテクチャ | Opus（ループ減で元取れる） |
| 長時間の自律作業 | Opus（30時間+の作業に強い） |

## Sources

- [Common workflows | Claude Code Docs](https://code.claude.com/docs/en/common-workflows)
- [The "think" tool: Enabling Claude to stop and think | Anthropic](https://www.anthropic.com/engineering/claude-think-tool)
- [Ultrathink is a Claude Code magic word | Hacker News](https://news.ycombinator.com/item?id=43739997)
- [Claude Code Thinking Levels: From Think to Ultra-Think | GoatReview](https://goatreview.com/claude-code-thinking-levels-think-ultrathink/)
- [What is UltraThink in Claude Code | ClaudeLog](https://claudelog.com/faqs/what-is-ultrathink/)
- [Claude's extended thinking | Anthropic](https://www.anthropic.com/news/visible-extended-thinking)
- [Building with extended thinking | Claude Docs](https://docs.claude.com/en/docs/build-with-claude/extended-thinking)
- [Extended thinking tips | Claude Docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/extended-thinking-tips)
- [Manage costs effectively | Claude Code Docs](https://code.claude.com/docs/en/costs)
- [Claude 3.7 Sonnet and Claude Code | Anthropic](https://www.anthropic.com/news/claude-3-7-sonnet)
