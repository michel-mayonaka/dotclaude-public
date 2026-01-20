---
prompt: "explore comet エージェントブラウザ"
date: 2026-01-20 18:50
skill: research/explore
skill_version: v1.2.0
skill_hash: e2bbc82
model: claude-opus-4-5-20251101
tags:
  - ai-tools/comet-browser
  - ai-tools/browser-automation
  - claude-code/mcp-integration
hearing: []
---

# Comet Browser 調査レポート

## 概要

CometはPerplexity AIが開発したAIネイティブブラウザ。2025年7月にリリースされ、同年10月に無料化された。単なる検索支援ではなく、Webサイトとの対話（クリック、フォーム入力、ページ遷移）を自然言語で指示できる「エージェンティック」なブラウザとして注目されている。

## 主な特徴

- **自然言語でのタスク実行**: 「このページを要約して」「ホテルを予約して」など、日本語/英語の自然言語で指示可能
- **マルチタブ連携**: 複数タブを横断して情報を抽出・統合できる
- **Autopilotモード**: 複雑なタスクを検知すると自動で連続操作を実行
- **ビジュアル認識ベース**: アクセシビリティツリーに依存しない画面認識
- **MCP対応**: Claude Codeと連携可能な`comet-mcp`サーバーが存在

## ユースケース

- **Web調査・情報収集**: 「このトピックについて調べて表にまとめて」
- **予約・購入自動化**: ホテル予約、価格比較、フォーム入力
- **メール・カレンダー操作**: Gmail、Google Calendarとの連携
- **データ抽出**: 記事からスプレッドシートへの転記

## 公式リソース

- [公式サイト](https://www.perplexity.ai/comet)
- [Getting Started](https://www.perplexity.ai/comet/gettingstarted)
- [公式ブログ - Introducing Comet](https://www.perplexity.ai/hub/blog/introducing-comet)

## Claude Code連携: comet-mcp

**comet-mcp**はClaude CodeからCometを操作するためのMCPサーバー。

### インストール

```json
// ~/.claude.json に追加
{
  "mcpServers": {
    "comet": {
      "command": "npx",
      "args": ["-y", "comet-mcp"]
    }
  }
}
```

### 利用可能なツール

| ツール | 機能 |
|--------|------|
| `comet_connect` | Cometに接続（専用インスタンス、ポート9223） |
| `comet_ask` | タスク送信して応答待機 |
| `comet_poll` | 長時間タスクの進捗確認 |
| `comet_stop` | タスク停止 |
| `comet_screenshot` | スクリーンショット取得 |
| `comet_mode` | モード切替（search, research, labs, learn） |
| `comet_folders` | 研究フォルダ管理 |
| `comet_library` | 既存の研究履歴を検索 |

### アーキテクチャ

```
Claude Code → MCP Server → CDP (port 9223) → Comet → Perplexity AI
```

- 個人のブラウザとは分離された専用インスタンスで実行
- Claudeは高レベルな指示を出し、Cometが具体的な操作を判断・実行

## 関連技術・代替案

| ツール | 特徴 | 適用シーン |
|--------|------|-----------|
| **Comet** | ビジュアル認識、高い操作成功率 | 汎用的なWeb操作 |
| **Playwright Agents** | アクセシビリティツリー依存 | a11y対応済みサイト |
| **Stagehand** | 開発者向け低レベルAPI | カスタム自動化 |
| **browser-use** | Pythonベース、オープンソース | 開発環境との統合 |
| **BrowserOS** | オープンソース、プライバシー重視 | セルフホスト志向 |
| **ChatGPT Atlas** | OpenAI製、2025年10月リリース | ChatGPTユーザー |

## 制限・注意点

- **プライバシー**: 画面情報がPerplexityサーバーに送信される（ローカル処理オプションなし）
- **セキュリティ懸念**: MCP API経由でローカルコマンド実行が可能な脆弱性が報告されている
- **複雑なタスク**: 単純タスク成功率85%、複雑な指示は誤解釈の可能性あり
- **有料機能**: 一部高度な機能はPerplexity Pro/Max契約が必要な場合あり

## Sources

- [Comet Browser: a Personal AI Assistant - Perplexity](https://www.perplexity.ai/comet)
- [Perplexity's Comet in Action: Real Examples of AI Browser Assistance](https://www.usaii.org/ai-insights/perplexity-comet-in-action-real-examples-of-ai-browser-assistance)
- [Comet: Perplexity's AI browser gets personal | IBM](https://www.ibm.com/think/news/comet-perplexity-take-agentic-browser)
- [AI Browsers: Comet, Dia, and the Coming Battle for the Web](https://beam.ai/agentic-insights/ai-browsers-are-here-comet-dia-and-the-coming-battle-for-the-web)
- [Comet (browser) - Wikipedia](https://en.wikipedia.org/wiki/Comet_(browser))
- [comet-mcp by simplicianokelly52 | Glama](https://glama.ai/mcp/servers/@simplicianokelly52/comet_mcp)
- [Comet's MCP API Allows AI Browsers to Execute Local Commands | SquareX Labs](https://labs.sqrx.com/comet-mcp-api-allows-ai-browsers-to-execute-local-commands-dec185fb524b)
