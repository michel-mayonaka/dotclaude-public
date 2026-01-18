---
prompt: ""
date: 2026-01-17 14:42
skill: unknown
skill_hash: ""
tags:
  - claude-code/desktop
hearing: []
---

# Claude Desktop 概要調査

## 概要

Claude Desktopは、Anthropicが提供するClaudeのネイティブデスクトップアプリケーション。Webブラウザを介さず、ローカル環境でClaudeを利用できる。

## 基本情報

| 項目 | 内容 |
|------|------|
| 対応OS | macOS 11+、Windows 10+ |
| 価格 | 無料（Claude Free/Pro/Team/Enterprise） |
| ダウンロード | [claude.com/download](https://claude.com/download) |
| インストーラー形式 | PKG（macOS）、MSIX/EXE（Windows） |

## 主な機能

### 基本機能
- **チャット**: Claude AIとの会話
- **ファイル作成・編集**: スプレッドシート、ドキュメント、スライド、PDF生成
- **長い会話のサポート**: 自動要約により長時間の会話が可能
- **クロスデバイス同期**: 会話、プロジェクト、メモリ、設定の同期

### デスクトップ特有の機能
- **クイックアクセス**: ドック/タスクバーから即座に起動
- **ウィンドウ共有**: 画面共有をチャットに取り込み（macOS）
- **音声入力**: 音声でのプロンプト入力（macOS）
- **スクリーンショット**: 画面キャプチャの取り込み
- **ドラッグ＆ドロップ**: ファイルの直接取り込み

### プライバシー機能
- **Incognitoモード**: 履歴・メモリに保存されない一時的な会話
- トレーニングデータとしても使用されない

## MCP（Model Context Protocol）

### MCPとは
「AIのUSB-C」と呼ばれる、LLMと外部ツール・データソースを接続する標準プロトコル。

### 仕組み
- **MCPサーバー**: ローカルで動作するプログラム
- **MCPクライアント**: Claude Desktopに組み込まれている
- サーバーが提供するツールをClaudeが利用（ユーザー承認のもと）

### 設定方法
設定ファイル: `~/.config/Claude/claude_desktop_config.json`（Linux）

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/Users/username/Desktop"
      ]
    }
  }
}
```

### Desktop Extensions
MCPサーバーを簡単にインストールできる仕組み。

- **形式**: `.mcpb` ファイル
- **特徴**: ワンクリックインストール、依存関係を自動解決
- **設定**: Settings > Extensions から管理

### 利用可能なMCPサーバー例
- ファイルシステムアクセス
- GitHub連携
- Slack連携
- MATLAB連携
- Docker連携

## Cowork機能

Claude Max契約者（$100/月〜）向けの機能。

- ローカルファイルとツールに直接アクセス
- 非技術者向けのClaude Code的機能
- Connectors経由でAsana、Notion、PayPal等と連携
- Chrome拡張と連携してWeb操作も可能

詳細は [claude-cowork.md](./claude-cowork.md) を参照。

## Claude Code連携

Claude Desktopアプリ内でClaude Codeを利用可能。

- 複数のローカル/リモートセッションを同時実行
- 開発者向けのコーディング、リサーチ、作業更新

## インストール手順

### macOS
1. [claude.com/download](https://claude.com/download) からDMGをダウンロード
2. DMGを開き、Applicationsフォルダにドラッグ
3. 必要に応じてシステム環境設定 > セキュリティで許可

### Windows
1. [claude.com/download](https://claude.com/download) からインストーラーをダウンロード
2. インストーラーを実行
3. MSIXが動作しない場合は、設定 > 開発者向けでサイドローディングを有効化

### Linux（非公式）
- [claude-desktop-debian](https://github.com/aaddrick/claude-desktop-debian) などのコミュニティプロジェクトを利用

## 利用可能なモデル

| モデル | 特徴 |
|--------|------|
| Claude Opus 4.5 | 最も強力なフロンティアモデル |
| Claude Sonnet 4.5 | エージェント、コーディング、コンピュータ利用に最適 |
| Claude Haiku 4.5 | 最速、最もコスト効率的 |

## エンタープライズ機能

- **バージョン管理**: 更新のテスト・承認を制御可能
- **自動SSO認証**: マネージドデバイス向け
- **Desktop Extensions管理**: Team/Enterpriseプランで管理者制御
- **カスタム拡張機能**: 独自のMCPサーバーをアップロード可能

## Claude Desktop vs Web版

| 項目 | Desktop | Web |
|------|---------|-----|
| MCP対応 | ○ | × |
| ファイルシステムアクセス | ○ | × |
| クイックアクセス | ○ | △ |
| オフライン | △（要インターネット） | × |
| インストール | 必要 | 不要 |

## Sources

- [Installing Claude Desktop | Claude Help Center](https://support.claude.com/en/articles/10065433-installing-claude-desktop)
- [Download Claude | Claude](https://claude.com/download)
- [Claude Desktop 2025 Ultimate Guide | Skywork](https://skywork.ai/blog/ai-agent/claude-desktop-2025-ultimate-guide/)
- [Getting Started with Local MCP Servers | Claude Help Center](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop)
- [One-click MCP server installation for Claude Desktop | Anthropic](https://www.anthropic.com/engineering/desktop-extensions)
- [Connect to local MCP servers | Model Context Protocol](https://modelcontextprotocol.io/docs/develop/connect-local-servers)
- [The Model Context Protocol with Claude Desktop and Docker | Docker](https://www.docker.com/blog/the-model-context-protocol-simplifying-building-ai-apps-with-anthropic-claude-desktop-and-docker/)
- [Claude Code on desktop | Claude Code Docs](https://code.claude.com/docs/en/desktop)
- [Anthropic launches Cowork | VentureBeat](https://venturebeat.com/technology/anthropic-launches-cowork-a-claude-desktop-agent-that-works-in-your-files-no)
