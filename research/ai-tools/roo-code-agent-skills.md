---
prompt: ""
date: 2026-01-15 02:16
skill: unknown
skill_hash: ""
tags:
  - ai-tools/roo-code
hearing: []
---

# Roo Code Agent Skills 調査レポート

## 概要

Roo Code Agent Skillsは、AIエージェントが特定のタスクに対応するための指示、スクリプト、リソースをパッケージ化した機能。2025年12月27日のv3.38.0で導入された。Claude Codeのスキル機能と互換性を持ち、再利用可能なワークフローをフォルダ構造で管理できる。

## 主な特徴

- **オンデマンド読み込み**: リクエストがスキルの説明にマッチした時のみ読み込み（Progressive Disclosure）
- **カスタム指示との違い**: 全体に適用されるカスタム指示と異なり、必要な時だけアクティベート
- **バンドル資産対応**: スクリプト、テンプレート、参照ファイルをスキルと一緒にパッケージ可能
- **モード別対応**: モード固有のスキルディレクトリをサポート

## ディレクトリ構造

```
# グローバルスキル
~/.roo/skills/{skill-name}/SKILL.md

# プロジェクトスキル
<project-root>/.roo/skills/{skill-name}/SKILL.md

# モード固有スキル
.roo/skills-code/      # Codeモード専用
.roo/skills-architect/ # Architectモード専用
.roo/skills-{modeSlug}/ # その他モード用
```

### 優先順位

1. プロジェクトモード固有スキル
2. プロジェクト汎用スキル
3. グローバルスキル

## SKILL.mdのフォーマット

### フロントマター（必須）

```yaml
---
name: pdf-processing
description: Extract text and tables from PDF files using Python libraries
---
```

### 命名規則

- **name**: 1〜64文字、小文字英数字とハイフンのみ、連続ハイフン不可
- **description**: 1〜1024文字、スキル使用時機を具体的に記述
- ディレクトリ名とフロントマターの`name`は一致が必要

## Progressive Disclosure アーキテクチャ

| レベル | 段階 | 説明 |
|--------|------|------|
| Level 1 | Discovery | 各SKILL.mdのフロントマター（name, description）のみ解析・保持 |
| Level 2 | Instructions | リクエストマッチ時にSKILL.md全文を読み込み |
| Level 3 | Resources | 必要時にバンドルファイル（スクリプト、テンプレート）をオンデマンド発見 |

## ユースケース

- PDF処理ワークフローのパッケージ化
- APIドキュメント生成の標準化
- チーム固有のコーディング規約の共有
- プロジェクト固有の開発フローの自動化

## Claude Code スキルとの互換性

| 項目 | Claude Code | Roo Code |
|------|-------------|----------|
| **保存先** | `.claude/skills/<name>/SKILL.md` | `.roo/skills/<name>/SKILL.md` |
| **フォーマット** | フロントマター + Markdown | フロントマター + Markdown |
| **Progressive Disclosure** | 対応 | 対応 |
| **相互運用** | 可能（パス変更のみ） | 可能 |

> スキルの設計上、他のモデル・ツールでも利用可能。スキルフォルダをCodex CLIやGemini CLIに渡しても動作する。

## 公式リソース

- [Skills | Roo Code Documentation](https://docs.roocode.com/features/skills)
- [GitHub - RooCodeInc/Roo-Code](https://github.com/RooCodeInc/Roo-Code)
- [Roo Code 公式サイト](https://roocode.com/)

## 関連技術・代替案

- **Claude Code Skills**: Anthropic公式CLIツールのスキル機能
- **OpenCode Skills**: Claude互換のスキルパスをサポート
- **Cline**: Roo Codeのフォーク元

## Sources

- [Skills | Roo Code Documentation](https://docs.roocode.com/features/skills)
- [Roo Code 3.38.0 Release Notes](https://docs.roocode.com/update-notes/v3.38.0)
- [GitHub - RooCodeInc/Roo-Code](https://github.com/RooCodeInc/Roo-Code)
- [Agent Skills - Claude Code Docs](https://code.claude.com/docs/en/skills)
- [Claude Code vs Roo Code Comparison](https://berryhill.dev/posts/claude-code-versus-roo-code-which-ai-coding-tool-is-right-for-you)
- [Claude Skills are awesome - Simon Willison](https://simonwillison.net/2025/Oct/16/claude-skills/)
