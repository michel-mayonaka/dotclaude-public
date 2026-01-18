---
prompt: "claude-memについての調査をお願い"
date: 2026-01-15 15:15
skill: research/deep-dive
skill_hash: d64dbe4
tags:
  - claude-code/memory
  - ai-tools/mcp
hearing: []
---

# Claude-Mem 詳細調査レポート

## エグゼクティブサマリー

Claude-Memは、Claude Code向けの永続的メモリプラグインである。セッション間でコンテキストを自動的に保持し、AIによる圧縮・意味検索を提供する。SQLite + ChromaDBのハイブリッドストレージ、6つのライフサイクルフック、3層ワークフローによるトークン効率化（約10倍の節約）が特徴。GitHub Stars 4,100+の活発なプロジェクトで、Endless Modeなどの実験的機能も開発中。

---

## 1. 基本概念

### 1.1 定義と背景

**Claude-Mem**は、thedotmack氏が開発したClaude Code用のオープンソースプラグインである。正式名称は「Persistent Memory Compression System built for Claude Code」。

セッション終了後もコンテキストを保持し、次回セッション開始時に関連情報を自動注入することで、「毎回プロジェクトを説明し直す」問題を解決する。

### 1.2 解決する問題

| 問題 | Claude-Memの解決策 |
|------|-------------------|
| セッション間のコンテキスト喪失 | 自動的な観察キャプチャ＋永続化 |
| 大量の履歴によるトークン消費 | AI圧縮＋段階的情報開示 |
| 過去の決定・バグ修正の忘却 | 意味検索による関連情報取得 |
| 手動でのメモ管理の負担 | 自動カテゴリ分類＋検索機能 |

### 1.3 主要な構成要素

```
Claude-Mem
├── Plugin Hooks (6ファイル) - ライフサイクルイベントキャプチャ
├── Worker Service - Claude Agent SDK + Express API (ポート37777)
├── Database Layer - SQLite + FTS5 + ChromaDB
├── mem-search Skill - 段階的開示を伴う検索
└── Viewer UI - Webベースのリアルタイム可視化
```

---

## 2. アーキテクチャ / 仕組み

### 2.1 全体構造

```
┌─────────────────────────────────────────────────────────────┐
│                     Claude Code Session                      │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Lifecycle Hooks (6個)                     │
│  SessionStart → UserPromptSubmit → PostToolUse → Stop       │
│                    → Summary → SessionEnd                    │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     Worker Service                           │
│              Express API (port 37777) + Bun                  │
│                  Claude Agent SDK処理                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Database Layer                            │
│  ┌──────────────┐              ┌──────────────────────┐     │
│  │   SQLite     │              │     ChromaDB         │     │
│  │  + FTS5      │◄────────────►│  Vector Embeddings   │     │
│  │ (メタデータ)  │              │    (意味検索)         │     │
│  └──────────────┘              └──────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 主要コンポーネント

#### ライフサイクルフック

| フック | トリガー | 処理内容 |
|-------|---------|---------|
| SessionStart | セッション開始 | 過去10セッションのコンテキスト注入、Bunワーカー起動 |
| UserPromptSubmit | ユーザー入力 | セッション作成、入力保存 |
| PostToolUse | ツール実行後 | ツール実行結果のキャプチャ（100回以上対応） |
| Stop | 中断時 | 中断状態の保存 |
| Summary | 応答完了後 | セッションサマリー生成 |
| SessionEnd | セッション終了 | 最終クリーンアップ、完了マーク |

#### Worker Service

- **技術**: Express.js 4.18 + Bun（プロセス管理）
- **ポート**: 37777（カスタマイズ可能）
- **機能**:
  - 10個の検索エンドポイント
  - Claude Agent SDKによるAI処理
  - Server-Sent Events (SSE)によるリアルタイム通信

#### データベース層

| コンポーネント | 用途 | 特徴 |
|--------------|------|------|
| SQLite | メタデータ保存 | FTS5による全文検索、bun:sqliteドライバ |
| ChromaDB | ベクトル埋め込み | 意味論的検索、ハイブリッド検索 |

### 2.3 データフロー

**メモリパイプライン**:
```
Hook (stdin) → Database → Worker Service → SDK Processor → Database → 次セッション
```

**検索パイプライン**:
```
ユーザークエリ → MCP ツール → HTTP API → SessionSearch → FTS5/Chroma → 結果返却
```

---

## 3. 技術的詳細

### 3.1 技術スタック

| 層 | 技術 |
|---|---|
| 言語 | TypeScript (ES2022, ESNext modules) |
| ランタイム | Node.js 18+ |
| プロセス管理 | Bun |
| データベース | SQLite 3 (bun:sqlite driver) |
| ベクトルDB | ChromaDB |
| HTTPサーバー | Express.js 4.18 |
| リアルタイム通信 | Server-Sent Events (SSE) |
| UIフレームワーク | React + TypeScript |

### 3.2 MCP検索ツール（4つ）

Claude-Memは3層ワークフローパターンを採用し、約10倍のトークン節約を実現：

| ツール | 説明 | トークン消費 |
|-------|------|------------|
| `search` | コンパクトインデックス取得 | ~50-100/結果 |
| `timeline` | 時系列コンテキスト取得 | 可変 |
| `get_observations` | フィルタ後のID詳細取得 | ~500-1,000/結果 |
| `mem-search` | スキルベースの自然言語検索 | 約2,250トークン節約 |

**使用例**:
```javascript
// Step 1: インデックス検索
search(query="authentication bug", type="bugfix", limit=10)

// Step 2: 関連IDを特定（例: #123, #456）

// Step 3: 詳細取得
get_observations(ids=[123, 456])
```

### 3.3 ファイル構造

```
~/.claude-mem/
├── archives/           # 圧縮されたトランスクリプトバックアップ
├── chroma/             # ChromaDBベクトルデータベース
├── trash/              # スマートトラッシュ（リカバリ可能）
├── hooks/              # フック設定
├── logs/               # 操作ログ
├── settings.json       # 設定ファイル
└── claude-mem.db       # SQLiteメタデータデータベース
```

### 3.4 設定オプション

`~/.claude-mem/settings.json`（初回実行時に自動作成）:

```json
{
  "aiModel": "claude-sonnet-4-5-20250929",
  "workerPort": 37777,
  "dataDirectory": "~/.claude-mem",
  "logLevel": "info",
  "contextInjection": {
    "enabled": true,
    "maxSessions": 10
  }
}
```

| 設定項目 | 説明 | デフォルト |
|---------|------|----------|
| aiModel | 観察生成に使用するモデル | claude-sonnet |
| workerPort | Worker ServiceのHTTPポート | 37777 |
| dataDirectory | データ保存ディレクトリ | ~/.claude-mem |
| logLevel | ログ詳細度 | info |
| contextInjection.maxSessions | 注入する過去セッション数 | 10 |

---

## 4. 実践ガイド

### 4.1 インストール方法

```bash
# Claude Codeセッション内で実行
> /plugin marketplace add thedotmack/claude-mem
> /plugin install claude-mem
```

Claude Codeを再起動すると、前回セッションのコンテキストが自動的に表示される。

### 4.2 基本的な使い方

#### 自動動作

インストール後は**自動的に動作**：
- セッション開始時に過去のコンテキストが注入される
- ツール使用が自動的にキャプチャされる
- セッション終了時にサマリーが生成される

#### 手動検索

```
「先週のauthentication関連の作業を見せて」
```

Claudeが自動的にMCP検索ツールを呼び出し、関連する過去の観察を取得。

### 4.3 高度な使い方

#### プライバシー制御（`<private>`タグ）

機密情報を永続化から除外：

```html
<private>
API_KEY=sk-1234567890abcdef
DATABASE_PASSWORD=secret123
</private>
```

- フック層（エッジ処理）でタグが除去される
- 現在のセッションでは使用可能、長期メモリには保存されない

#### Web Viewer

`http://localhost:37777` でアクセス：
- リアルタイムメモリストリーム
- 設定管理UI
- 観察の閲覧・検索

#### フォルダコンテキストファイル

プロジェクトフォルダに自動生成される `CLAUDE.md` ファイル：
- プロジェクト固有のコンテキストを保持
- Gitワークツリー対応

### 4.4 ベストプラクティス

1. **3層ワークフローの遵守**
   - `search` → `timeline` → `get_observations` の順序を守る
   - `get_observations` への直接アクセスを避ける（トークン節約）

2. **Context Engineering**
   - 最適なトークンセットのキュレーション
   - 段階的情報開示（Progressive Disclosure）の活用

3. **プライバシー管理**
   - 機密情報には `<private>` タグを使用
   - コンプライアンス要件に応じた設定

---

## 5. パターンとアンチパターン

### 5.1 推奨パターン

#### パターン1: 段階的検索

**状況**: 過去の作業履歴を効率的に検索したい

**実装**:
```javascript
// 良い例: 3層ワークフロー
search(query="database migration", limit=10)  // ~500トークン
// → IDを確認
get_observations(ids=[relevant_ids])           // 必要な分のみ
```

**利点**: トークン消費を最小化

#### パターン2: カテゴリフィルタリング

**状況**: 特定タイプの観察のみを取得したい

**実装**:
```javascript
search(query="auth", type="bugfix", date_range="last_week")
```

**利点**: ノイズを除去し、関連性の高い結果を取得

### 5.2 アンチパターン

#### アンチパターン1: 直接詳細取得

**問題**:
```javascript
// 悪い例: 直接get_observationsを呼び出し
get_observations(ids=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
```

**影響**: 不必要なトークン消費（~5,000-10,000トークン）

**代替案**: 必ず `search` で絞り込んでから取得

#### アンチパターン2: 機密情報の未保護

**問題**: APIキーやパスワードをそのまま入力

**影響**: 長期メモリに保存され、将来のセッションで露出するリスク

**代替案**: `<private>` タグで囲む

---

## 6. パフォーマンスと最適化

### 6.1 パフォーマンス特性

| 指標 | 値 | 備考 |
|-----|-----|------|
| 3層ワークフロー効率 | ~10x節約 | フィルタ前の詳細取得比 |
| mem-searchスキル効率 | ~2,250トークン節約 | MCP直接使用比 |
| SessionStartフック | 数秒〜 | データベースサイズに依存 |

### 6.2 最適化テクニック

#### データベースインデックス

SessionStartフックが遅い場合：

```sql
-- ~/.claude-mem/claude-mem.db で実行
CREATE INDEX IF NOT EXISTS idx_observations_session
  ON observations(session_id);
CREATE INDEX IF NOT EXISTS idx_observations_created
  ON observations(created_at);
```

#### ポート変更

ポート37777が使用中の場合：

```bash
export CLAUDE_MEM_WORKER_PORT=38000
```

### 6.3 Endless Mode（Beta）

**概要**: 生体記憶アーキテクチャに触発された実験的機能

**問題**: 標準Claude Codeセッションは約50ツール使用後にコンテキスト制限に到達

**解決策**: 2層メモリシステム
- **Working Memory**: 圧縮された観察のみ（~500トークン/観察）
- **Archive Memory**: フル出力をディスクに保存

**主張される効果**:
- トークン消費: 最大95%削減
- ツール呼び出し: 約20倍増加
- スケーリング: O(N²) → O(N)

**注意**: ベータ版、理論モデリングに基づく数値、独立ベンチマーク未実施

**有効化**: `http://localhost:37777` → Settings → Beta Channel

---

## 7. 制限事項と注意点

### 7.1 既知の制限

| 制限 | 詳細 | 対処法 |
|-----|------|-------|
| Claude Code専用 | 他のAIツールでは使用不可 | mcp-memory-service等を検討 |
| ローカル保存のみ | クラウド同期なし | 手動バックアップ |
| 処理遅延 | AI処理に時間がかかる | 非同期処理で軽減 |
| Endless Modeの不安定性 | ベータ機能 | 重要な作業では使用を避ける |

### 7.2 よくある問題と解決策

| 問題 | 原因 | 解決策 |
|------|------|--------|
| "Exceeded token limit"エラー | 3層ワークフロー未遵守 | search→timeline→get_observations順に |
| SessionStartフックが遅い | データベースインデックス不足 | SQLiteインデックス作成 |
| Web Viewer接続不可 | ポート競合 | 別ポートに変更 |
| 処理キュー詰まり | 5分以上処理中状態 | ワーカー再起動で自動リセット |
| ChromaDBインストール失敗 | Python環境の問題 | uvの手動インストール |

### 7.3 セキュリティ考慮事項

- **ローカルストレージ**: すべてのデータはローカルに保存
- **プライバシータグ**: `<private>` で機密情報を除外可能
- **アクセス制御**: Worker ServiceはlocalhostのみでListen
- **ライセンス**:
  - メインコード: AGPL-3.0
  - ragtime/: PolyForm Noncommercial License 1.0.0

---

## 8. エコシステムと関連技術

### 8.1 関連ツール・ライブラリ

| ツール | 説明 | URL |
|--------|------|-----|
| mcp-memory-service | 13+ツール対応のMCPメモリサーバー | [GitHub](https://github.com/doobidoo/mcp-memory-service) |
| OpenMemory MCP | クロスツールメモリ共有 | [Mem0](https://mem0.ai/blog/introducing-openmemory-mcp) |
| claude-memory | Anthropic純正メモリツール | [Docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool) |
| claude-code-vector-memory | セッションサマリーのベクトル検索 | [GitHub](https://github.com/christian-byrne/claude-code-vector-memory) |

### 8.2 代替技術との比較

| 特徴 | Claude-Mem | mcp-memory-service | OpenMemory MCP | CLAUDE.md |
|------|------------|-------------------|----------------|-----------|
| **対象** | Claude Code専用 | 13+ツール | MCP互換ツール | Claude全般 |
| **ストレージ** | SQLite + Chroma | Chroma + Cloudflare | Docker (ローカル) | ファイル |
| **自動キャプチャ** | あり | あり | あり | 手動 |
| **トークン効率** | ~10x節約 | Natural Triggers | 共有コンテキスト | N/A |
| **ベクトル検索** | あり | あり | あり | なし |
| **セットアップ** | 1行コマンド | MCP設定 | Docker | ファイル作成 |

### 8.3 Claude Code統合

Claude-MemはClaude Codeのプラグインシステムを活用：

```
~/.claude/plugins/
└── claude-mem/
    ├── plugin.json       # プラグイン定義
    ├── scripts/          # ビルド済みフック
    └── skills/           # mem-searchスキル
```

---

## 9. 今後の展望

### 9.1 ロードマップ

**公開情報に基づく開発方向**:
- Endless Modeの安定化
- パフォーマンス最適化
- 多言語対応の拡充（現在28言語）
- Pro機能の開発（ヘッドレス、オープンソースコアは維持）

### 9.2 コミュニティ動向

- **GitHub Stars**: 4,100+ (2026年1月時点)
- **活発な開発**: v9.0.0で大幅な改善（フォルダコンテキスト、Git対応等）
- **コミュニティ貢献**: awesome-claude-codeで推奨リソースとして掲載

---

## 10. まとめと推奨事項

### 10.1 総評

| 評価軸 | 判定 | 備考 |
|-------|------|------|
| 機能性 | 優秀 | 自動キャプチャ、意味検索、プライバシー制御 |
| 使いやすさ | 良好 | 1行インストール、自動動作 |
| パフォーマンス | 良好 | 3層ワークフローで効率化 |
| 安定性 | 良好 | ただしEndless Modeはベータ |
| コミュニティ | 活発 | 4,100+ stars、継続的な更新 |

### 10.2 推奨される使用シーン

1. **長期プロジェクト**: セッション間のコンテキスト維持が重要
2. **複雑なコードベース**: 過去の決定・変更履歴の参照が必要
3. **チーム開発**: 共通のコンテキストファイル（CLAUDE.md）活用
4. **デバッグ作業**: 過去のバグ修正履歴の検索

### 10.3 次のステップ

1. **インストール**: `/plugin marketplace add thedotmack/claude-mem && /plugin install claude-mem`
2. **設定確認**: `~/.claude-mem/settings.json` をカスタマイズ
3. **Web Viewer確認**: `http://localhost:37777` でUIを確認
4. **プライバシー設定**: 必要に応じて `<private>` タグを活用
5. **（オプション）Endless Mode試用**: Beta Channelで実験

---

## 参考リソース

### 公式リソース

- [GitHub Repository](https://github.com/thedotmack/claude-mem)
- [Official Documentation](https://docs.claude-mem.ai/introduction)
- [Architecture Overview](https://docs.claude-mem.ai/architecture/overview)
- [Official Website](https://claude-mem.ai/)

### 学習リソース

- [Claude-Mem: Giving Claude Code a Long-Term Memory (Medium)](https://medium.com/coding-nexus/claude-mem-giving-claude-code-a-long-term-memory-7f90b46d6cf5)
- [Claude-Mem: Memory Compression Plugin Tutorial](https://www.decisioncrafters.com/claude-mem-revolutionary-memory-compression-plugin/)
- [Give Claude Long-Term Memory: Hands-on Guide](https://www.vibesparking.com/en/blog/ai/claude-code/claude-mem/2025-12-09-claude-mem-long-term-memory/)
- [Stop Repeating Yourself: Give Claude Code a Memory](https://www.producttalk.org/give-claude-code-a-memory/)

### 関連ツール

- [mcp-memory-service](https://github.com/doobidoo/mcp-memory-service)
- [OpenMemory MCP](https://mem0.ai/blog/introducing-openmemory-mcp)
- [Claude Memory Tool (Official)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)

---

## Sources

- [GitHub - thedotmack/claude-mem](https://github.com/thedotmack/claude-mem)
- [Introduction - Claude-Mem Documentation](https://docs.claude-mem.ai/introduction)
- [Architecture Overview - Claude-Mem](https://docs.claude-mem.ai/architecture/overview)
- [Beta Features - Claude-Mem](https://docs.claude-mem.ai/beta-features)
- [Troubleshooting - Claude-Mem](https://docs.claude-mem.ai/troubleshooting)
- [Getting Started - Claude-Mem](https://docs.claude-mem.ai/usage/getting-started)
- [Claude-Mem: Giving Claude Code a Long-Term Memory - Medium](https://medium.com/coding-nexus/claude-mem-giving-claude-code-a-long-term-memory-7f90b46d6cf5)
- [mcp-memory-service - GitHub](https://github.com/doobidoo/mcp-memory-service)
- [How Claude's memory and MCP work - Mintlify](https://www.mintlify.com/blog/how-claudes-memory-and-mcp-work)
- [OpenMemory MCP - Mem0](https://mem0.ai/blog/introducing-openmemory-mcp)
- [DeepWiki - thedotmack/claude-mem](https://deepwiki.com/thedotmack/claude-mem)
- [awesome-claude-code - GitHub Issue #167](https://github.com/hesreallyhim/awesome-claude-code/issues/167)
