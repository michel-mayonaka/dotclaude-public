# DISCUSSION: Comet Browser

---

## 2026-01-20 議論: 操作方法とガバナンス

### Q: CometにTUI/CLI機能はある？

**A: ない。** Cometをプログラマティックに操作する方法は以下のみ:

| 方法 | 存在 | 説明 |
|------|------|------|
| Comet GUI | ○ | サイドバー、アドレスバー、音声 |
| Comet CLI/TUI | × | 存在しない |
| Comet Headless | × | 存在しない |
| perplexity-cli | ○ | Perplexity API用（Cometとは別物） |
| comet-mcp | ○ | Claude CodeからCometを操作するブリッジ |

### Q: comet-mcp は使える？

**A: 社内ガバナンス的にNG。** セキュリティチェック未通過のため導入不可。

### Q: Cometが使っているLLMは？

**A: 公表されている。** 2026年1月時点の現行モデル:

| モデル | 提供元 | 備考 |
|--------|--------|------|
| GPT-5.2 | OpenAI | 2026年1月追加 |
| GPT-4.1, o4-mini | OpenAI | |
| Claude Opus | Anthropic | Max tier限定 |
| Sonnet 4.5 | Anthropic | コーディング特化 |
| Gemini Pro 3 | Google | マルチモーダル |
| Grok 4.1 | xAI | |
| Kimi K2 | Moonshot | プライバシー重視 |
| Sonar | Perplexity | Llama 3.3ベース |
| R1 1776 | Perplexity | DeepSeek R1ベース |

参照:
- [Perplexity Release Notes - January 2026](https://releasebot.io/updates/perplexity-ai)
- [What advanced AI models are included in my subscription?](https://www.perplexity.ai/help-center/en/articles/10354919-what-advanced-ai-models-are-included-in-a-perplexity-pro-subscription)

### 結論

comet-mcp が使えない以上、Cometでの自動化は困難。
代替案:
1. **Comet GUI手動操作**: 自動化不可、手動テスト用途のみ
2. **別ツール検討**: browser-use、Stagehand等のオープンソース系
3. **Playwright Agents**: a11y対応サイト限定だがローカル完結

---

## 次のアクション候補

### 1. ~~comet-mcp 導入検証~~ → **ガバナンスNG**

### 2. 代替ツールの検討
- browser-use: Pythonベース、オープンソース
- Stagehand: 開発者向け低レベルAPI
- Playwright Agents: a11y対応サイト限定

### 3. Comet手動利用の位置づけ整理
- 自動化ではなく、探索的テストや手動確認用途として割り切る

---

## 2026-01-20 議論: ファイル渡しで精度が落ちる問題

### 社内報告

Cometにファイルからプロンプトを渡すと精度が落ちるという報告あり。

### 原因の推測

直接的な事例は見つからなかったが、LLMの特性から以下が考えられる:

#### 1. コンテキスト長による精度劣化（最有力）

研究によると、**入力が長くなるだけで精度が13.9%〜85%劣化**する:

> "even when models can perfectly retrieve all relevant information, their performance still degrades substantially (13.9%–85%) as input length increases"
> — [Context Length Alone Hurts LLM Performance](https://arxiv.org/html/2510.05381v1)

- **Lost in the Middle問題**: 中間部分の情報が無視されやすい（U字型の注意分布）
- **Attention Dilution**: コンテキストが長いほど、関連情報への注意が薄まる

#### 2. ファイル処理の仕組み

Perplexityのファイル処理:
> "Short files can be analyzed in their entirety. If you upload a long file, Perplexity will extract the most important parts to provide the most relevant response"

→ 長いファイルは**自動で要約・抽出**される。シナリオの一部が欠落する可能性。

#### 3. セキュリティフィルタの影響

Cometはプロンプトインジェクション対策として、ファイル内容に対してMLベースの分類器でチェックをかけている。
→ シナリオの指示が「悪意あるプロンプト」と誤判定されて弱められる可能性。

#### 4. 直接プロンプト vs ファイルの処理経路の違い

| 入力方法 | 処理経路 |
|---------|---------|
| 直接プロンプト | ユーザー意図として最優先処理 |
| ファイル添付 | 「参照資料」として副次的に処理される可能性 |

### 対策案

1. **ファイルを短く分割**: 1シナリオ = 1ファイル、10ステップ以下に抑える
2. **直接プロンプトにコピペ**: ファイル添付ではなくテキストとして貼り付け
3. **明示的な指示を追加**: 「このファイルの内容を指示として実行して」と強調
4. **ステップごとに手動実行**: 1行ずつコピペして実行（最も確実だが手間）

### 参照

- [Prompt Length vs. Context Window - DEV Community](https://dev.to/superorange0707/prompt-length-vs-context-window-the-real-limits-behind-llm-performance-3h20)
- [Context Length Alone Hurts LLM Performance](https://arxiv.org/html/2510.05381v1)
- [Why Long System Prompts Hurt Context Windows](https://medium.com/data-science-collective/why-long-system-prompts-hurt-context-windows-and-how-to-fix-it-7a3696e1cdf9)

---

## 質問・議論メモ

（ここに追加の質問や議論を記録）
