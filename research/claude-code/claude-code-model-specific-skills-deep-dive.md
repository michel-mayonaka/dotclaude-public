---
prompt: "claudecodeは使用するモデルに応じてskillsのプロンプトを調整した方がパフォーマンスは出るのか？"
date: 2026-01-15 14:30
skill: research/deep-dive
skill_hash: d64dbe4
tags:
  - claude-code/skills
  - claude-code/model
hearing: []
---

# Claude Code モデル別Skills プロンプト最適化 詳細調査レポート

## エグゼクティブサマリー

Claude Codeにおいて、使用するモデル（Opus/Sonnet/Haiku）に応じてSkillsのプロンプトを調整することは、**パフォーマンス向上に効果がある**。Anthropic公式ドキュメントでも各モデルの特性に応じたプロンプト調整が推奨されており、実測では5-11%の改善が報告されている。ただし、モデル別プロンプト管理には維持コストが伴うため、費用対効果を考慮した戦略的な導入が必要である。

---

## 1. 基本概念

### 1.1 定義と背景

**モデル別プロンプト最適化**とは、LLMの各モデル（Opus、Sonnet、Haiku）の特性・能力・応答傾向に合わせて、同一タスクに対するプロンプトを調整する手法である。

Claudeモデルファミリーには3つの階層が存在する：
- **Opus**: 最高性能、複雑な推論・分析向け
- **Sonnet**: バランス型、日常的な開発タスク向け
- **Haiku**: 高速・低コスト、単純なタスク向け

### 1.2 解決する問題

1. **プロンプトの非移植性**: あるモデル用に最適化されたプロンプトは、別モデルでは性能が劣化する
2. **Model Drifting**: モデル間でプロンプトを再利用すると、出力品質が著しく低下する現象
3. **リソースの非効率**: 高性能モデルに過剰なガイダンス、軽量モデルに不足したガイダンスを与えると効率が悪化

### 1.3 主要な構成要素

| 構成要素 | 説明 |
|---------|------|
| SKILL.md | Skillの定義ファイル（YAMLメタデータ + Markdown指示） |
| モデル指定 | `model: "claude-opus-4-20250514"` または `inherit` |
| プロンプト本文 | モデル特性に応じた指示内容 |
| allowed-tools | スキル実行時のツール制限 |

---

## 2. アーキテクチャ / 仕組み

### 2.1 全体構造

Claude Agent Skillsは「プロンプトベースのメタツールアーキテクチャ」として設計されている：

```
ユーザー入力
    ↓
Skill選択（LLMによるセマンティックマッチング）
    ↓
会話コンテキスト注入
    ├── メタデータメッセージ（ユーザー可視）
    └── 詳細指示メッセージ（API専用）
    ↓
実行コンテキスト修正
    ├── ツール権限の変更
    ├── モデルの動的切り替え
    └── トークン予算の調整
    ↓
タスク実行
```

### 2.2 主要コンポーネント

#### Skill Tool（メタツール）

APIリクエストの`tools`配列に存在し、利用可能なスキルの説明を動的に生成する。システムプロンプトには含まれない。

#### 会話コンテキスト注入

2つのユーザーメッセージを挿入：
- **表示用メッセージ** (`isMeta: false`): UIに表示される状態情報
- **API用メッセージ** (`isMeta: true`): Claudeのみに送信される詳細指示

#### 実行コンテキスト修正

```javascript
contextModifier(context) {
  // ツール権限の事前承認
  // モデルの動的切り替え
  // トークン予算の調整
}
```

### 2.3 モデル選択フロー

```
タスク受信
    ↓
複雑度評価
    ├── 単純（Haiku向け）: UIスキャフォールディング、小規模修正
    ├── 中程度（Sonnet向け）: 機能実装、テスト、リファクタリング
    └── 複雑（Opus向け）: アーキテクチャ設計、深い分析、マルチステップ推論
    ↓
モデル選択 → プロンプト適用
```

---

## 3. 技術的詳細

### 3.1 モデル別のプロンプト特性

#### Opus 4.5の特性

| 特性 | 詳細 |
|-----|------|
| システムプロンプト感度 | 前モデルより高い（過剰反応のリスクあり） |
| 推奨プロンプトスタイル | 穏やかな表現（`CRITICAL: MUST`→`Use this tool when...`） |
| "think"への感度 | 高い（`consider`, `evaluate`に置換推奨） |
| 得意タスク | 複雑な推論、長期セッション、アーキテクチャ設計 |

```text
# Opus向けプロンプト例
Your response should be comprehensive and consider all edge cases.
Evaluate the architectural implications before proceeding.
```

#### Sonnet 4.5の特性

| 特性 | 詳細 |
|-----|------|
| バランス | 知性と速度の最適なバランス |
| 並列ツール実行 | 積極的（システムパフォーマンスがボトルネックになることも） |
| 推奨プロンプトスタイル | 明確で具体的な指示 |

```text
# Sonnet向けプロンプト例
Execute the following steps in order:
1. Read the configuration file
2. Validate the schema
3. Apply the changes
```

#### Haiku 4.5の特性

| 特性 | 詳細 |
|-----|------|
| 速度 | 最速（Sonnetの2倍以上） |
| コスト | 最低（Sonnetの1/3） |
| 推奨プロンプトスタイル | 簡潔、タスク分割、明示的なガイダンス |
| 制限 | 長いセッションでコンテキスト追跡が困難 |

```text
# Haiku向けプロンプト例
Task: Fix the typo in line 42.
File: src/utils.ts
Change: "recieve" → "receive"
```

### 3.2 モデル別プロンプト調整の定量的効果

| 調査/手法 | 改善率 | 条件 |
|----------|-------|------|
| Arize Prompt Learning（一般） | +5.19% | SWE Bench Liteでの評価 |
| Arize Prompt Learning（リポジトリ特化） | +10.87% | 同一リポジトリでの訓練・テスト |
| 構造化プロンプト（XML） | +39% | ユーザー報告ベース |
| 構造化データ処理精度 | +40% | フリーフォームテキスト比較 |

### 3.3 SKILL.mdでのモデル指定

```yaml
---
name: complex-analysis
description: 複雑なコード分析を実行
model: "claude-opus-4-20250514"  # 特定モデルを使用
allowed-tools: "Read,Grep,Glob"
---
```

または継承：

```yaml
---
model: inherit  # セッションのモデルを継承（デフォルト）
---
```

---

## 4. 実践ガイド

### 4.1 モデル別Skillプロンプト設計戦略

#### 戦略1: 単一プロンプト + モデル継承（シンプル）

```yaml
---
name: code-review
model: inherit
---
# コードレビュースキル
以下の観点でレビューを実行してください...
```

**メリット**: 管理が簡単、モデル切り替えが柔軟
**デメリット**: モデル特性を活かしきれない

#### 戦略2: モデル別Skill分割（詳細制御）

```
skills/
├── code-review/
│   └── SKILL.md           # Sonnet用（デフォルト）
├── code-review-deep/
│   └── SKILL.md           # Opus用（詳細分析）
└── code-review-quick/
    └── SKILL.md           # Haiku用（簡易チェック）
```

**メリット**: モデル特性を最大活用
**デメリット**: 管理コスト増加

#### 戦略3: 条件分岐型プロンプト（中間）

```markdown
# コードレビュースキル

## 基本指示
コードの品質を評価してください。

## モデル別ガイダンス
<if_opus>
複雑なアーキテクチャの問題、非同期処理のバグ、
リソースリークの可能性を深く分析してください。
</if_opus>

<if_haiku>
明らかな構文エラーとスタイル違反に焦点を当ててください。
</if_haiku>
```

### 4.2 推奨ワークフロー

```
1. Sonnetで最適化を開始（バランスが良いため）
2. Haikuへの適用時は簡略化
   - 指示を短く
   - タスクを分割
   - 明示的なステップを追加
3. Opusへの適用時は拡張
   - スコープを広げる
   - 創造的自由度を許容
   - 詳細な出力を期待
```

### 4.3 オーケストレーションパターン

**opusplan モード**:
```
Opus（計画フェーズ）→ Sonnet（実装フェーズ）
```

**sonnet + haiku 協調**:
```
Sonnet（計画・統合）→ 複数のHaiku（並列タスク実行）→ Sonnet（結果検証）
```

---

## 5. パターンとアンチパターン

### 5.1 推奨パターン

#### パターン1: Progressive Disclosure（段階的情報開示）

**状況**: Skill読み込み時のトークン消費を最適化したい

**実装**:
```yaml
---
name: complex-task
---
# 概要
基本的な指示のみを記載

詳細は `/scripts/detailed-guide.md` を参照してください。
```

**利点**: 初期コンテキストを軽量化、必要時のみ詳細を読み込み

#### パターン2: タスク分解（Haiku向け）

**状況**: Haikuで複雑なタスクを実行したい

**実装**:
```markdown
# 段階的実行指示

Step 1: ファイル一覧を取得
Step 2: 各ファイルを順番に処理
Step 3: 結果を集約

**重要**: 各ステップを完了してから次に進んでください。
```

#### パターン3: 明示的ツール指示（Opus向け）

**状況**: Opusの過剰反応を防ぎたい

**実装**:
```markdown
# コード分析スキル

Use the Read tool when you need to examine file contents.
Avoid making assumptions about code you haven't inspected.

（CRITICAL: MUST のような強い表現は使用しない）
```

### 5.2 アンチパターン

#### アンチパターン1: 汎用プロンプトの流用

**問題**: GPT-4向けプロンプトをそのままClaude Codeに適用

**影響**:
- Claude向けではドキュメントを先頭に配置すべき（GPTは指示を先頭）
- XML構造化がClaudeでは効果的

**代替案**: モデル別に構造を調整

#### アンチパターン2: Haikuへの複雑な指示

**問題**: Opus向けの詳細プロンプトをHaikuに適用

**影響**:
- コンテキスト追跡が困難
- 長いセッションで性能低下

**代替案**: タスクを分割し、短い指示に変換

#### アンチパターン3: 過剰なCRITICAL指示（Opus 4.5向け）

**問題**:
```markdown
CRITICAL: You MUST ALWAYS use this tool when...
```

**影響**: Opus 4.5は過剰反応し、不必要なツール呼び出しが発生

**代替案**:
```markdown
Use this tool when the task requires...
```

---

## 6. パフォーマンスと最適化

### 6.1 パフォーマンス特性

| モデル | SWE-bench Verified | 速度 | コスト |
|-------|-------------------|------|--------|
| Opus 4.5 | 80.9% | 1x | 高 |
| Sonnet 4.5 | 〜75% | 2-3x | 中 |
| Haiku 4.5 | 73.3% | 5-6x | 低 |

### 6.2 最適化テクニック

#### トークン予算の最適化

- `<available_skills>` セクション: 15,000文字制限
- SKILL.md本文: 5,000語未満を推奨
- 詳細情報は外部ファイルに分離

#### 並列実行の制御（Sonnet）

```markdown
<use_parallel_tool_calls>
If you intend to call multiple tools and there are no dependencies,
make all independent calls in parallel.
</use_parallel_tool_calls>
```

逆に抑制する場合：
```markdown
Execute operations sequentially with brief pauses between each step.
```

### 6.3 コスト効率の最適化

| シナリオ | 推奨モデル | 理由 |
|---------|----------|------|
| UIスキャフォールディング | Haiku | 高速・低コスト |
| 機能実装 | Sonnet | バランス |
| 最終レビュー | Opus | 深い分析 |
| 並列サブタスク | Haiku | スループット重視 |

---

## 7. 制限事項と注意点

### 7.1 既知の制限

1. **プロンプト移植性の欠如**
   - モデル変更時は再評価・再調整が必要
   - 「プロンプトの移植性は現時点では存在しない」

2. **スキルの自動選択の非決定性**
   - Claudeによるセマンティックマッチングは非決定的
   - 重要なワークフローでは信頼性に課題

3. **モデル切り替えの永続化問題**
   - `/model`コマンドでの変更がセッション再開時にリセットされる
   - settings.jsonの手動編集が必要な場合あり

4. **スキル同期の制限**
   - Claude Code、Claude.ai、APIで別々に管理
   - 自動同期は未サポート

### 7.2 よくある問題と解決策

| 問題 | 原因 | 解決策 |
|------|------|--------|
| Opusの過剰なツール呼び出し | 強い指示表現に過敏 | 穏やかな表現に変更 |
| Haikuのコンテキスト喪失 | 長いセッション | タスク分割 |
| スキルの誤選択 | セマンティックマッチング | descriptionの明確化 |
| モデルドリフト | モデル更新 | 定期的な再評価 |

### 7.3 維持コストの考慮

- **Skill-rules.json**: アクティベーションルールの更新が必要
- **トークンオーバーヘッド**: 各アクティベーションで50-100トークン追加
- **テスト**: モデル更新時の回帰テスト

**推奨**: 大規模チーム・複雑なコードベースでは効果的、小規模プロジェクトではオーバーヘッドに注意

---

## 8. エコシステムと関連技術

### 8.1 関連ツール・ライブラリ

| ツール | 説明 | URL |
|--------|------|-----|
| claude-code-prompt-optimizer | Opus 4.1の拡張思考でプロンプトを最適化 | [GitHub](https://github.com/johnpsasser/claude-code-prompt-optimizer) |
| Arize Prompt Learning | メタプロンプティングによる自動最適化 | [Arize Blog](https://arize.com/blog/claude-md-best-practices-learned-from-optimizing-claude-code-with-prompt-learning/) |
| PromptBridge | クロスモデルプロンプト転送フレームワーク | [arXiv](https://arxiv.org/html/2512.01420) |

### 8.2 代替アプローチとの比較

| アプローチ | メリット | デメリット |
|-----------|---------|-----------|
| 単一プロンプト（モデル非依存） | 管理が簡単 | 性能が最適化されない |
| モデル別プロンプト | 最高性能 | 維持コスト高 |
| 自動プロンプト最適化 | 労力削減 | ブラックボックス化 |
| opusplanモード | 計画と実行を最適化 | 設定が複雑 |

### 8.3 Claude Code統合

```yaml
# .claude/settings.json
{
  "model": "claude-sonnet-4-5-20250929",
  "opusplan": true
}
```

---

## 9. 今後の展望

### 9.1 ロードマップ

- **sonnetplan機能**: Sonnet（計画）+ Haiku（実行）の自動切り替え（Feature Request #9749）
- **自動モデルルーティング**: タスク複雑度に基づく動的モデル選択
- **スキル同期**: Claude.ai、API、Claude Code間の自動同期

### 9.2 コミュニティ動向

- **Prompt Learning研究**: 自動プロンプト最適化の活発な研究
- **クロスモデル転送**: PromptBridgeなどのプロンプト移植技術の発展
- **LLM評価駆動の最適化**: 単純なスコアリングから質的フィードバックへの移行

---

## 10. まとめと推奨事項

### 10.1 総評

**結論: モデル別のSkillsプロンプト調整は効果的だが、段階的な導入を推奨**

| 評価軸 | 判定 | 備考 |
|-------|------|------|
| パフォーマンス向上 | 効果あり | 5-11%の改善が実証済み |
| 公式サポート | あり | Anthropic公式ドキュメントで推奨 |
| 維持コスト | 中〜高 | モデル更新時の再調整が必要 |
| 費用対効果 | 状況依存 | 大規模プロジェクトで効果大 |

### 10.2 推奨される使用シーン

1. **大規模・複雑なコードベース**: モデル特性を活かした最適化が効果的
2. **高頻度で使用するSkill**: 最適化投資の回収が容易
3. **品質が重要なワークフロー**: Opusでの深い分析が価値を生む
4. **コスト最適化が必要**: Haikuへの簡略化で大幅なコスト削減

### 10.3 次のステップ

1. **現状評価**: 現在のSkillsの使用頻度・パフォーマンスを計測
2. **重要Skill特定**: 最適化効果が高いSkillを特定
3. **段階的導入**:
   - Phase 1: opusplanモードの有効化
   - Phase 2: 高頻度Skillのモデル別調整
   - Phase 3: オーケストレーションパターンの導入
4. **継続的評価**: モデル更新時の再評価プロセスを確立

---

## 参考リソース

### 公式リソース

- [Prompting best practices - Claude Docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-4-best-practices)
- [Agent Skills - Claude Code Docs](https://code.claude.com/docs/en/skills)
- [Model configuration - Claude Code Docs](https://code.claude.com/docs/en/model-config)
- [Models overview - Claude Docs](https://platform.claude.com/docs/en/about-claude/models/overview)

### 学習リソース

- [Claude Agent Skills: A First Principles Deep Dive](https://leehanchung.github.io/blogs/2025/10/26/claude-skills-deep-dive/)
- [CLAUDE.md: Best Practices Learned from Optimizing Claude Code with Prompt Learning](https://arize.com/blog/claude-md-best-practices-learned-from-optimizing-claude-code-with-prompt-learning/)
- [Claude Code customization guide](https://alexop.dev/posts/claude-code-customization-guide-claudemd-skills-subagents/)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)

### 研究論文

- [PromptBridge: Cross-Model Prompt Transfer](https://arxiv.org/html/2512.01420)
- [Exploring Prompt Optimization - LangChain](https://blog.langchain.com/exploring-prompt-optimization/)
- [GEPA: Building State-of-the-Art Enterprise Agents](https://www.databricks.com/blog/building-state-art-enterprise-agents-90x-cheaper-automated-prompt-optimization)

---

## Sources

- [Prompting best practices - Claude Docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-4-best-practices)
- [CLAUDE.md: Best Practices - Arize](https://arize.com/blog/claude-md-best-practices-learned-from-optimizing-claude-code-with-prompt-learning/)
- [Model configuration - Claude Code Docs](https://code.claude.com/docs/en/model-config)
- [Claude Agent Skills: A First Principles Deep Dive](https://leehanchung.github.io/blogs/2025/10/26/claude-skills-deep-dive/)
- [Anthropic Claude Models Complete Guide - CodeGPT](https://www.codegpt.co/blog/anthropic-claude-models-complete-guide)
- [Claude AI Models Compared: Opus vs Sonnet vs Haiku](https://claude-ai.chat/comparison/opus-vs-sonnet-vs-haiku/)
- [Which Claude Model Is Best for Coding](https://www.dataannotation.tech/developers/which-claude-model-is-best-for-coding)
- [Portability of LLM Prompts](https://www.vivekhaldar.com/articles/portability-of-llm-prompts/)
- [Claude Skills: definition, use cases, and limitations - Portkey](https://portkey.ai/blog/claude-skills-definition-use-cases-and-limitations/)
- [Prompt Engineering Best Practices for Claude 4 / GPT / Gemini](https://www.dataunboxed.io/blog/prompt-engineering-best-practices-complete-comparison-matrix)
- [Exploring Prompt Optimization - LangChain](https://blog.langchain.com/exploring-prompt-optimization/)
- [PromptBridge: Cross-Model Prompt Transfer](https://arxiv.org/html/2512.01420)
