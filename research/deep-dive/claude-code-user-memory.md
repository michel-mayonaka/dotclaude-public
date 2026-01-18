---
prompt: "claudecodeでchatgptのようなユーザーメモリ込みのやり取りをするにはどういうアプローチがいいか調査したい"
date: 2026-01-18 10:30
skill: dot-research/deep-dive
skill_hash: d64dbe4
tags:
  - claude-code/memory
hearing: []
---

# Claude CodeでChatGPTライクなユーザーメモリを実現する方法 詳細調査レポート

## エグゼクティブサマリー

Claude CodeでChatGPTのようなユーザーメモリ機能を実現するには、複数のアプローチが存在する。**標準機能**としてCLAUDE.mdファイルと`#`プレフィックスによる即座メモリ保存がある。より高度な実装には**MCPサーバー**（Anthropic公式memory-server、Basic Memory、Knowledge Graph等）を活用する方法がある。さらに**Hooks**を使った自動化（claude-mem等）で、セッション開始時のコンテキスト注入やセッション終了時の自動保存も可能。ChatGPTのメモリが「自動抽出+会話履歴参照」の4層アーキテクチャなのに対し、Claude Codeは「明示的保存+ファイルベース」のアプローチを取るが、MCPサーバーを組み合わせることで同等以上の機能を実現できる。

---

## 1. 基本概念

### 1.1 ChatGPTのメモリ機能との比較

| 機能 | ChatGPT | Claude Code（標準） | Claude Code + MCP |
|------|---------|-------------------|------------------|
| 自動メモリ抽出 | ⭐ 自動 | ❌ 手動 | ⭐ 自動化可能 |
| 会話履歴参照 | ⭐ 全履歴 | ❌ セッション内のみ | ⭐ 可能 |
| ユーザー制御 | ⭐ UI/会話 | ⭐ ファイル編集 | ⭐ 両方 |
| プライバシー | ☁️ クラウド | ⭐ ローカル | ⭐ ローカル |
| バージョン管理 | ❌ 不可 | ⭐ Git対応 | ⭐ Git対応 |
| プロジェクト別 | ⭐ Projects | ⭐ CLAUDE.md | ⭐ ナレッジグラフ |

### 1.2 ChatGPTメモリの仕組み（参考）

ChatGPTのメモリは4層アーキテクチャ：

```
┌─────────────────────────────────────────────┐
│  1. User Interface Layer                    │
│     - メモリの可視化・管理                    │
│     - Temporary Chat機能                    │
├─────────────────────────────────────────────┤
│  2. Saved Memories（Bio Tool）              │
│     - タイムスタンプ付きで順次保存             │
│     - ユーザーが直接管理可能                  │
├─────────────────────────────────────────────┤
│  3. Chat History Reference                  │
│     - 過去の全会話を参照                     │
│     - 興味・好みを学習                       │
├─────────────────────────────────────────────┤
│  4. Active Context                          │
│     - セッション固有のメモリロード             │
│     - 関連メモリを選択的に注入               │
└─────────────────────────────────────────────┘
```

**重要**: ChatGPTはRAG（ベクトルDB検索）ではなく、上記4層で構成

### 1.3 Claude Codeの設計思想

Claude Codeは**明示的・ファイルベース**のアプローチ：

- **透明性**: すべてのメモリがMarkdownファイルとして可視
- **バージョン管理**: Gitでメモリの履歴を追跡可能
- **ポータビリティ**: プロジェクト移動時もメモリを持ち運び可能
- **チーム共有**: CLAUDE.mdをチームで共有可能

---

## 2. アプローチ一覧

### 2.1 アプローチ比較表

| アプローチ | 難易度 | 自動化 | 検索性 | 構造化 | 推奨用途 |
|-----------|--------|--------|--------|--------|----------|
| CLAUDE.md（標準） | ⭐ 低 | ❌ | ❌ | ❌ | 個人・小規模 |
| # プレフィックス | ⭐ 低 | △ | ❌ | ❌ | 即座保存 |
| MCP Memory Server | ⭐⭐ 中 | ⭐ | ⭐ | ⭐ | 長期利用 |
| Basic Memory | ⭐⭐ 中 | ⭐ | ⭐ | ⭐ | 知識管理 |
| Knowledge Graph | ⭐⭐⭐ 高 | ⭐ | ⭐⭐ | ⭐⭐ | 関係性重視 |
| claude-mem (Hooks) | ⭐⭐⭐ 高 | ⭐⭐ | ⭐ | ⭐ | 完全自動化 |

---

## 3. アプローチ1: CLAUDE.md（標準機能）

### 3.1 概要

Claude Code標準のメモリシステム。ファイルベースで透明性が高い。

### 3.2 ファイル階層

```
~/.claude/
├── CLAUDE.md              # グローバル（全プロジェクト共通）
└── rules/
    ├── preferences.md     # 個人設定
    └── workflows.md       # ワークフロー

/project-root/
├── CLAUDE.md              # プロジェクト共通（Git管理）
├── CLAUDE.local.md        # 個人用（.gitignore）
└── .claude/
    └── rules/
        └── *.md           # 追加ルール
```

### 3.3 メモリの追加方法

#### 方法1: # プレフィックス（即座保存）

```
# 常にbunを使用し、npmは使わない
```

→ Claude Codeが保存先を確認:
- Project memory (./CLAUDE.md)
- Personal memory (~/.claude/CLAUDE.md)

#### 方法2: /memory コマンド

```
/memory
```

→ エディタでCLAUDE.mdを開いて編集

#### 方法3: 直接ファイル編集

```bash
vim ~/.claude/CLAUDE.md
```

### 3.4 ベストプラクティス

```markdown
# ~/.claude/CLAUDE.md の例

## コーディングスタイル
- 2スペースインデント
- TypeScript strict mode
- async/await優先（Promiseチェーンより）

## コミットルール
- Conventional Commits形式
- 日本語でコミットメッセージ

## ツール設定
- パッケージマネージャー: bun
- テストフレームワーク: vitest
- リンター: biome
```

### 3.5 制限事項

| 制限 | 説明 |
|------|------|
| 検索機能なし | 全テキストがコンテキストに読み込まれる |
| スケーラビリティ | ファイルが大きくなると精度低下 |
| 自動抽出なし | 手動でメモリを追加する必要 |
| セッション間の会話履歴なし | 過去の会話は参照不可 |

---

## 4. アプローチ2: MCP Memory Server

### 4.1 概要

Anthropic公式またはサードパーティのMCPサーバーで永続メモリを提供。

### 4.2 Anthropic公式 Memory Server

#### インストール

```bash
# Claude Codeで
/mcp add memory npx -y @modelcontextprotocol/server-memory --memory-path ~/.claude-memory
```

#### 設定ファイル（~/.claude/settings.json）

```json
{
  "mcpServers": {
    "memory": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-memory",
        "--memory-path",
        "/Users/username/.claude-memory"
      ]
    }
  }
}
```

#### 提供されるツール

| ツール | 説明 |
|--------|------|
| `create_entities` | エンティティ（人、場所、概念）を作成 |
| `create_relations` | エンティティ間の関係を定義 |
| `add_observations` | 事実やメモを追加 |
| `search_nodes` | セマンティック検索 |
| `read_graph` | ナレッジグラフ全体を読み込み |

#### 使用例

```
# 会話中に
「私の名前は田中で、TypeScriptとRustが得意です」

# Claudeが自動的に
create_entities: [{name: "田中", entityType: "person", observations: ["TypeScriptが得意", "Rustが得意"]}]
```

### 4.3 Basic Memory

#### インストール

```bash
# uv推奨
uv tool install basic-memory

# Claude Codeに追加
claude mcp add basic-memory basic-memory mcp
```

#### 特徴

- Markdownファイルベースのナレッジグラフ
- リアルタイム同期（`basic-memory sync --watch`）
- プロジェクト切り替えに対応
- Claude Desktop/Codeで共有可能

#### ディレクトリ構造

```
~/basic-memory/
├── project-a/
│   ├── architecture.md
│   └── decisions.md
└── project-b/
    └── notes.md
```

### 4.4 Knowledge Graph Memory（mcp-knowledge-graph）

#### 特徴

- 名前付きデータベース（work, personal, health等）
- プロジェクト自動検出（.aimディレクトリ）
- エンティティ・リレーション・オブザベーションの構造

#### インストール

```bash
claude mcp add knowledge-graph npx -y mcp-knowledge-graph
```

---

## 5. アプローチ3: Hooks による自動化

### 5.1 概要

Claude Codeのライフサイクルイベントにフックして、メモリの自動保存・注入を行う。

### 5.2 claude-mem

#### 特徴

- セッション中のすべてのツール呼び出しを自動キャプチャ
- AI（agent-sdk）で圧縮・要約
- 次回セッション開始時に関連コンテキストを自動注入

#### インストール

```bash
npm install -g claude-mem
```

#### 設定（~/.claude/settings.json）

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "command": "claude-mem capture"
      }
    ],
    "SessionStart": [
      {
        "command": "claude-mem inject"
      }
    ],
    "SessionEnd": [
      {
        "command": "claude-mem compress"
      }
    ]
  }
}
```

#### 動作フロー

```
SessionStart
    ↓
claude-mem inject → 過去10セッションのコンテキストを注入
    ↓
[作業中]
    ↓
PostToolUse → ツール呼び出しをキャプチャ
    ↓
SessionEnd
    ↓
claude-mem compress → AIで圧縮して保存
```

### 5.3 Continuous-Claude-v3

#### 特徴

- Ledger（台帳）とHandoff（引き継ぎ）でステート管理
- MCP実行時のコンテキスト汚染防止
- 複数エージェントの隔離されたコンテキストウィンドウ

#### 使用例

```bash
# クローン
git clone https://github.com/parcadei/Continuous-Claude-v3

# 設定
cp config.example.json config.json
```

---

## 6. アプローチ4: カスタムワークフロー設計

### 6.1 ChatGPTライクな自動メモリ抽出

#### 設計パターン

```
会話入力
    ↓
[抽出フェーズ] ← LLMで重要情報を抽出
    ↓
[分類フェーズ] ← エンティティタイプを判定
    ↓
[保存フェーズ] ← MCPサーバーに保存
    ↓
次回セッション
    ↓
[検索フェーズ] ← 関連メモリを取得
    ↓
[注入フェーズ] ← コンテキストに追加
```

#### 実装例（Hooksを使用）

```json
// ~/.claude/settings.json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "command": "node ~/.claude/scripts/extract-memories.js",
        "timeout": 5000
      }
    ]
  }
}
```

```javascript
// ~/.claude/scripts/extract-memories.js
const { execSync } = require('child_process');

// 標準入力からプロンプトを取得
let prompt = '';
process.stdin.on('data', data => prompt += data);
process.stdin.on('end', async () => {
  // 重要情報の抽出（簡易版）
  const patterns = [
    /私の名前は(.+?)です/,
    /(.+?)が好きです/,
    /いつも(.+?)を使っています/
  ];

  for (const pattern of patterns) {
    const match = prompt.match(pattern);
    if (match) {
      // MCPサーバーに保存
      execSync(`claude mcp call memory add_observation "${match[0]}"`);
    }
  }
});
```

### 6.2 ユーザープロファイル管理

#### ~/.claude/CLAUDE.md でのプロファイル管理

```markdown
# ユーザープロファイル

## 基本情報
- 名前: [自動更新]
- 役職: [自動更新]
- 使用言語: 日本語

## 技術スタック
- 言語: TypeScript, Python, Rust
- フレームワーク: React, FastAPI
- ツール: Neovim, tmux

## 好み
- コーディングスタイル: 関数型志向
- ドキュメント: 日本語で簡潔に
- テスト: TDD推奨
```

---

## 7. 推奨構成

### 7.1 個人利用（シンプル）

```
推奨構成:
├── ~/.claude/CLAUDE.md          # グローバル設定
├── プロジェクト/CLAUDE.md       # プロジェクト設定
└── MCP: memory-server           # 永続メモリ
```

**設定手順**:

1. グローバルCLAUDE.mdに基本設定を記述
2. MCP memory-serverをインストール
3. 会話中に「これを覚えて」と指示

### 7.2 チーム利用

```
推奨構成:
├── プロジェクト/CLAUDE.md       # チーム共有（Git管理）
├── プロジェクト/CLAUDE.local.md # 個人設定（.gitignore）
├── ~/.claude/CLAUDE.md          # 個人グローバル設定
└── MCP: basic-memory            # プロジェクト別ナレッジ
```

### 7.3 パワーユーザー（完全自動化）

```
推奨構成:
├── ~/.claude/CLAUDE.md
├── ~/.claude/settings.json      # Hooks設定
├── MCP: knowledge-graph         # ナレッジグラフ
└── Hooks: claude-mem            # 自動キャプチャ
```

**設定例**:

```json
// ~/.claude/settings.json
{
  "mcpServers": {
    "knowledge-graph": {
      "command": "npx",
      "args": ["-y", "mcp-knowledge-graph"]
    }
  },
  "hooks": {
    "SessionStart": [
      {"command": "claude-mem inject --last 10"}
    ],
    "SessionEnd": [
      {"command": "claude-mem compress --save"}
    ]
  }
}
```

---

## 8. 制限事項と注意点

### 8.1 ChatGPTとの機能差

| 機能 | ChatGPT | Claude Code |
|------|---------|-------------|
| 会話履歴の自動参照 | ⭐ ネイティブ | 要MCP/Hooks |
| メモリの自動抽出 | ⭐ ネイティブ | 要カスタム実装 |
| センシティブ情報の自動除外 | ⭐ あり | ❌ なし |
| メモリ容量 | 不明 | ストレージ依存 |

### 8.2 パフォーマンス考慮

- **CLAUDE.mdが大きくなると精度低下**: 重要情報が埋もれる
- **MCPサーバーの起動時間**: セッション開始が遅くなる可能性
- **Hooksのオーバーヘッド**: 複雑なスクリプトは遅延の原因

### 8.3 プライバシー

- **Claude Code**: すべてローカル保存（MCPサーバー含む）
- **ChatGPT**: OpenAIサーバーに保存
- **センシティブ情報**: Claude Codeでは自己管理が必要

---

## 9. 実践ガイド

### 9.1 今すぐ始める（5分）

```bash
# 1. グローバルCLAUDE.mdを作成
mkdir -p ~/.claude
cat << 'EOF' > ~/.claude/CLAUDE.md
# 私の設定

## コーディングスタイル
- TypeScript優先
- 2スペースインデント

## 好み
- 説明は日本語で
- コードコメントは英語で
EOF

# 2. Claude Codeで確認
claude
# /memory で確認
```

### 9.2 MCPメモリを追加（15分）

```bash
# 1. MCP memory-serverを追加
claude mcp add memory npx -y @modelcontextprotocol/server-memory --memory-path ~/.claude-memory

# 2. Claude Codeを再起動
claude

# 3. テスト
# 「私の名前は田中です。TypeScriptが得意です」と入力
# 「私について何を覚えていますか？」と確認
```

### 9.3 自動化を設定（30分）

```bash
# 1. claude-memをインストール
npm install -g claude-mem

# 2. 設定ファイルを編集
cat << 'EOF' > ~/.claude/settings.json
{
  "hooks": {
    "SessionStart": [
      {"command": "claude-mem inject"}
    ],
    "SessionEnd": [
      {"command": "claude-mem compress"}
    ]
  }
}
EOF

# 3. 動作確認
claude
# 通常通り作業
# 終了時に自動圧縮が実行される
```

---

## 10. まとめと推奨事項

### 10.1 総評

Claude CodeでChatGPTライクなユーザーメモリを実現することは**十分可能**。むしろ以下の点でChatGPTを上回る：

| 優位点 | 説明 |
|--------|------|
| 透明性 | すべてのメモリがファイルとして可視 |
| バージョン管理 | Git対応、履歴追跡可能 |
| プライバシー | 完全ローカル保存 |
| カスタマイズ性 | Hooks/MCPで自由に拡張 |
| チーム共有 | CLAUDE.mdをリポジトリで共有 |

### 10.2 推奨される使用シーン

| シーン | 推奨アプローチ |
|--------|---------------|
| 個人開発 | CLAUDE.md + MCP memory-server |
| チーム開発 | CLAUDE.md（Git共有） + Basic Memory |
| 長期プロジェクト | Knowledge Graph + Hooks自動化 |
| 複数プロジェクト | Basic Memory（プロジェクト切替対応） |

### 10.3 次のステップ

1. **まず**: ~/.claude/CLAUDE.md に基本設定を記述
2. **次に**: MCP memory-server をインストールして永続メモリを追加
3. **慣れたら**: Hooksで自動化を検討
4. **チームで**: CLAUDE.mdをGit管理し、ナレッジを共有

---

## 参考リソース

### 公式リソース

- [Claude Code Memory Documentation](https://code.claude.com/docs/en/memory)
- [MCP Memory Server](https://github.com/modelcontextprotocol/servers/tree/main/src/memory)
- [Claude Code Hooks Reference](https://code.claude.com/docs/en/hooks)

### サードパーティツール

- [Basic Memory](https://github.com/basicmachines-co/basic-memory)
- [mcp-knowledge-graph](https://github.com/shaneholloman/mcp-knowledge-graph)
- [claude-mem](https://github.com/thedotmack/claude-mem)
- [Continuous-Claude-v3](https://github.com/parcadei/Continuous-Claude-v3)

---

## Sources

- [Memory and new controls for ChatGPT - OpenAI](https://openai.com/index/memory-and-new-controls-for-chatgpt/)
- [Inside ChatGPT's Memory - Medium](https://medium.com/aimonks/inside-chatgpts-memory-how-the-most-sophisticated-memory-system-in-ai-really-works-f2b3f32d86b3)
- [How ChatGPT Remembers You - Embrace The Red](https://embracethered.com/blog/posts/2025/chatgpt-how-does-chat-history-memory-preferences-work/)
- [Manage Claude's memory - Claude Code Docs](https://code.claude.com/docs/en/memory)
- [Feature Request: Persistent Memory - GitHub](https://github.com/anthropics/claude-code/issues/14227)
- [Claude Memory Setup Guide - LobeHub](https://lobehub.com/mcp/randall-gross-claude-memory-mcp)
- [Adding Memory to Claude Code with MCP - Medium](https://medium.com/@brentwpeterson/adding-memory-to-claude-code-with-mcp-d515072aea8e)
- [Claude Code - Basic Memory](https://docs.basicmemory.com/integrations/claude-code/)
- [claude-mem - GitHub](https://github.com/thedotmack/claude-mem)
- [Hooks reference - Claude Code Docs](https://code.claude.com/docs/en/hooks)
- [Claude Code: 3 Plugins for a Super-Memory - Medium](https://blog.arbatov.dev/claude-code-3-plugins-for-a-super-memory-2c4b8ba9fdb5)
- [Stop Repeating Yourself: Give Claude Code a Memory](https://www.producttalk.org/give-claude-code-a-memory/)
- [Claude Code Memory Server - MCP Servers](https://mcpservers.org/servers/ViralV00d00/claude-code-memory)
