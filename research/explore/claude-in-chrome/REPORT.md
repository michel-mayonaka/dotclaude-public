---
prompt: "claude in chromeについて概要調査"
date: 2026-01-20
model: claude-opus-4-5
skill: research
skill_hash: ""
tags:
  - claude-code/chrome
  - ai-tools/claude
  - dev-workflow/browser-automation
hearing:
  - question: "Claude in Chromeの調査で、特に知りたいことはありますか？"
    answer: "全般的な概要 + 開発者向け機能"
---

# Claude in Chrome 概要調査

## 概要

Claude in Chromeは、Anthropicが提供するChrome拡張機能。ブラウザ内でClaudeがWebサイトを読み込み、クリック、ナビゲートし、タスクを自動化できる。

## 基本情報

| 項目 | 内容 |
|------|------|
| リリース | 2025年8月（パイロット版）、2025年12月（ベータ公開） |
| 対象プラン | Pro、Max、Team、Enterprise（有料プランのみ） |
| 対応ブラウザ | Google Chrome のみ（Brave、Arc等は非対応） |
| 拡張機能バージョン | v1.0.36 以上 |

## 利用可能なモデル

| プラン | 利用可能モデル |
|--------|----------------|
| Pro | Haiku 4.5 のみ |
| Max/Team/Enterprise | Opus、Sonnet、Haiku から選択可能 |

## 主な機能

### ブラウザ操作
- **ナビゲーション**: ページ遷移、スクロール
- **クリック・入力**: ボタンクリック、フォーム入力
- **マルチタブ管理**: 複数タブの同時操作
- **ウィンドウリサイズ**: 表示サイズの変更

### タスク自動化
- **フォーム入力**: 複数フォームへの自動データ入力
- **データ抽出**: Webページから構造化データを取得
- **マルチステップワークフロー**: 複数サイトにまたがる作業の自動化
- **スケジュール実行**: 日次・週次・月次の定期タスク

### 開発者向け機能
- **コンソールログ読み取り**: エラー、ネットワークリクエスト、DOM状態の直接確認
- **ライブデバッグ**: コンソールエラーを読み取りコードを修正
- **GIF記録**: ブラウザ操作のデモ動画化
- **Figmaデザイン検証**: デザインからUIを構築しブラウザで検証

### 連携サービス例
- Gmail
- Google Docs
- Google Calendar
- Slack
- Notion

## Claude Code連携

### 概要
Claude CodeからChrome拡張機能を制御し、ターミナルとブラウザを連携したワークフローが可能。

### 要件
- Claude Code CLI v2.0.73 以上
- Claude in Chrome 拡張機能 v1.0.36 以上

### セットアップ
```bash
# CLI更新
claude update

# Chrome連携を有効化
claude --chrome

# 接続確認
/chrome
```

### ワークフロー例
1. **ターミナルでビルド** → **ブラウザでテスト** → **エラーをデバッグ**
2. **Webスクレイピング** → **データ分析** → **コード生成** → **コミット**

### 使用例

```
# ローカルアプリのテスト
I just updated the login form validation. Can you open localhost:3000,
try submitting the form with invalid data, and check if the error
messages appear correctly?

# コンソールエラー調査
Open the dashboard page and check the console for any errors when
the page loads.

# データ入力自動化
I have a spreadsheet of customer contacts in contacts.csv. For each row,
go to our CRM at crm.example.com, click "Add Contact", and fill in the
name, email, and phone fields.
```

## インストール手順

1. **Google Chrome**を開く
2. **Chrome Web Store**でClaude in Chromeを検索
3. **「Add to Chrome」**をクリック
4. **Claudeアカウント**でログイン
5. **ピン留め**: パズルアイコンからClaude横の画鋲をクリック
6. **権限を許可**: ブラウザ連携に必要な権限を承認

## 権限モード

| モード | 説明 |
|--------|------|
| Ask before acting | 各アクション前に承認を要求 |
| Act without asking | 自律的に動作（承認なし） |

## 安全性

### アクセス制御
- **サイト単位の許可**: 特定ドメインのみにアクセス許可
- **権限の取り消し**: Settings から随時変更可能
- **高リスクアクション確認**: 公開、購入、データ共有時に追加確認

### ブロック対象カテゴリー
- 金融サービス
- 成人向けコンテンツ
- 海賊版コンテンツ

### セキュリティ対策

**プロンプトインジェクション対策**:
- 安全対策前: 攻撃成功率 23.6%
- 安全対策後: 攻撃成功率 11.2%
- DOM内の悪意あるフォームフィールド: 35.7% → 0%

**検出機構**:
- 悪意のある指示パターンの検出
- 異常なデータアクセスの監視

### ログイン・CAPTCHA対応
- ログイン画面やCAPTCHAでは一時停止
- ユーザーが手動で対応後、続行指示で再開

## 制限事項

- **対応ブラウザ**: Google Chrome のみ
- **モバイル**: 非対応
- **他Chromiumブラウザ**: Brave、Arc等は非対応
- **WSL**: 非対応
- **推奨外サイト**: 金融・法務・医療情報を含むサイト

## トラブルシューティング

### 拡張機能が検出されない
1. Chrome拡張機能（v1.0.36+）がインストール済みか確認
2. `claude --version` でCLI確認（v2.0.73+必須）
3. Chromeが起動しているか確認
4. `/chrome` で "Reconnect extension" を選択

### ブラウザが応答しない
1. モーダルダイアログ（alert/confirm/prompt）がないか確認
2. 新タブ作成を指示
3. 拡張機能を無効→有効に

## ベストプラクティス

| 項目 | 説明 |
|------|------|
| モーダル対応 | JavaScriptのalert/confirm/promptは手動で閉じる |
| 新規タブ使用 | 各セッションで新タブを作成 |
| コンソールフィルター | 全ログではなく特定パターンを検索指示 |

## Chrome DevTools MCP Server（高度な開発者向け）

より高度なブラウザ制御が必要な場合、Chrome DevTools MCP Server を利用可能。

### 概要

chrome-devtools-mcp は Chrome DevTools Protocol を使用して、AI エージェントがブラウザをフル制御・検査できる MCP サーバー。Gemini、Claude、Cursor、Copilot 等のコーディングエージェントで利用可能。

### インストール

```bash
# Claude Code に追加
claude mcp add chrome-devtools npx chrome-devtools-mcp@latest

# 確認
claude mcp list
```

### 接続方法

| 方法 | 対象 | 説明 |
|-----|------|------|
| 自動接続 | Chrome 144+ | 手動テストとエージェント操作の状態共有に最適 |
| 手動接続 | サンドボックス環境 | `--remote-debugging-port` でChrome起動 |

### 提供ツール一覧

| カテゴリ | ツール数 | 主な機能 |
|---------|---------|---------|
| Navigation | 7 | ページ遷移、タブ管理、履歴操作 |
| Emulation | 3 | デバイス・ネットワーク条件のエミュレーション |
| Performance | 3 | トレース記録、Core Web Vitals（INP, LCP, CLS）測定 |
| Network | 2 | HTTPリクエスト/レスポンス監視・フィルタリング |
| Debugging | 4 | スクリプト実行、コンソール取得、スクリーンショット、DOM スナップショット |

### パフォーマンス測定ワークフロー

```
1. performance_start_trace    # トレース開始
2. navigate_page              # 対象ページへ遷移
3. wait_for                   # ロード完了待機
4. performance_stop_trace     # トレース停止・分析
```

### セキュリティ注意

- MCP クライアントにブラウザの全コンテンツが公開される
- **開発・テスト用途のみ**に使用
- リモートデバッグ有効状態で機密サイト（銀行、個人情報を含むメール等）にアクセスしない

## Sources

- [Piloting Claude in Chrome | Claude](https://www.anthropic.com/news/claude-for-chrome)
- [Getting Started with Claude in Chrome | Claude Help Center](https://support.claude.com/en/articles/12012173-getting-started-with-claude-in-chrome)
- [Use Claude Code with Chrome (beta) | Claude Code Docs](https://code.claude.com/docs/en/chrome)
- [Claude in Chrome | Claude](https://claude.com/chrome)
- [Claude for Chrome: AI-Powered Browser Assistance | DataCamp](https://www.datacamp.com/tutorial/claude-for-chrome-ai-powered-browser-assistance-automation)
- [Claude Chrome extension: browser agent capabilities | DataStudios](https://www.datastudios.org/post/claude-chrome-extension-browser-agent-capabilities-productivity-workflows-and-privacy-implication)
- [Anthropic Launches Claude Chrome Plugin | Technobezz](https://www.technobezz.com/news/anthropic-launches-claude-chrome-plugin-for-paid-subscribers-2025-12-29-2lnd)
- [Chrome DevTools MCP - GitHub](https://github.com/ChromeDevTools/chrome-devtools-mcp)
- [Chrome DevTools MCP | Awesome MCP Servers](https://mcpservers.org/servers/benjaminr/chrome-devtools-mcp)
