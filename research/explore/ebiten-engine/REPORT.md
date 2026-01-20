---
prompt: "goのgame engine, ebiten engineに関して調査して"
date: 2026-01-19 12:30
skill: research/explore
skill_version: v1.2.0
skill_hash: e2bbc82
model: claude-opus-4-5-20251101
tags:
  - dev-workflow/game-development
  - reference/go-library
hearing:
  - question: "Ebiten Engine の調査はどのような深さで行いますか？"
    answer: "explore（概要調査）"
---

# Ebitengine (Ebiten) 調査レポート

## 概要

Ebitengine（旧称: Ebiten、読み方: エビテンジン）は、Go言語向けのオープンソース2Dゲームエンジン。シンプルなAPIでクロスプラットフォームな2Dゲーム開発が可能で、商用ゲームでの採用実績も多い。2013年から開発が続けられており、2025年で12周年を迎えた成熟したエンジン。

## 主な特徴

- **シンプルなAPI**: 「すべてが画像」という設計思想。画面、画像ファイル、オフスクリーンバッファもすべてImageオブジェクトとして扱う
- **高いパフォーマンス**: GPUを活用した描画、自動テクスチャアトラス、自動バッチ処理
- **広範なプラットフォームサポート**:
  - デスクトップ: Windows, macOS, Linux, FreeBSD
  - モバイル: iOS, Android
  - Web: WebAssembly
  - コンソール: Nintendo Switch
- **Pure Go実装（Windows）**: Windows環境ではCコンパイラ不要
- **カスタムシェーダー**: Kage言語によるシェーダー記述

## アーキテクチャ

### ゲームループ

```go
type Game interface {
    Update() error    // 1/60秒ごとに呼ばれる（ロジック更新）
    Draw(screen *ebiten.Image)  // フレームごとに呼ばれる（描画）
    Layout(outsideWidth, outsideHeight int) (screenWidth, screenHeight int)
}
```

### 描画最適化

- 複数の画像を内部でテクスチャアトラスに統合
- 描画操作を可能な限りバッチ処理
- グラフィックスコマンド数がパフォーマンスに影響

## ユースケース

- **2Dゲーム開発**: アクション、パズル、RPG、シューティングなど
- **レトロゲーム風ゲーム**: ピクセルアート系ゲームに適している
- **クロスプラットフォーム配信**: 1つのコードベースで複数プラットフォームに展開
- **プロトタイピング**: シンプルなAPIで素早く動くものを作れる
- **エミュレータ開発**: GameBoy、GBAエミュレータなどの事例あり

## 商用利用実績

- **Fishing Paradiso** (Odencat) - 200万DL以上
- **Bear's Restaurant** (Odencat) - 100万DL以上、Google Play Indie Games Festival 2019 Avex Award受賞
- **Mousebusters** (Odencat)
- **Meg's Monster** (Odencat)
- 2025年時点でコンソールゲーム9本リリース済み

## エコシステム

### GUIフレームワーク

| ライブラリ | 説明 |
|-----------|------|
| [Guigui](https://github.com/hajimehoshi/guigui) | 作者公式の実験的GUIフレームワーク（2025年開発中） |
| [Ebiten UI](https://github.com/ebitenui/ebitenui) | コミュニティ製の本格的UIライブラリ |
| [Furex](https://github.com/yottahmd/furex) | Flexboxレイアウト対応のUIフレームワーク |

### 関連ライブラリ

- **Tetra3D**: Ebitenベースの3Dソフトウェアレンダラー
- **pi**: Pico-8インスパイアのレトロゲームエンジン

## 関連技術・代替案

| エンジン | 特徴 |
|----------|------|
| **raylib-go** | raylib（C言語ライブラリ）のGoバインディング |
| **Engo** | Go製2Dゲームエンジン（Ebitenより機能豊富だが複雑） |
| **Azul3D** | 3Dゲームエンジン（開発終了） |

Ebitengineは Go で最も人気があり、実績のある選択肢。

## 2025年の動向

- v2.9 リリース（年1回のリリースペースに）
- Guigui（GUIフレームワーク）の開発に注力
- コンソールゲーム3本リリース（累計9本に）
- 成熟期に入り、新機能追加よりも安定性・周辺ライブラリの充実にフォーカス

## Getting Started

```bash
# インストール
go get github.com/hajimehoshi/ebiten/v2

# Hello World
```

```go
package main

import (
    "github.com/hajimehoshi/ebiten/v2"
    "github.com/hajimehoshi/ebiten/v2/ebitenutil"
)

type Game struct{}

func (g *Game) Update() error { return nil }

func (g *Game) Draw(screen *ebiten.Image) {
    ebitenutil.DebugPrint(screen, "Hello, World!")
}

func (g *Game) Layout(outsideWidth, outsideHeight int) (int, int) {
    return 320, 240
}

func main() {
    ebiten.RunGame(&Game{})
}
```

## 公式リソース

- [公式サイト](https://ebitengine.org/)
- [ドキュメント](https://ebitengine.org/en/documents/)
- [GitHub](https://github.com/hajimehoshi/ebiten)
- [Go Package](https://pkg.go.dev/github.com/hajimehoshi/ebiten/v2)
- [Examples](https://ebitengine.org/en/examples/)
- [Hello, World! チュートリアル](https://ebitengine.org/en/tour/hello_world.html)

## Sources

- [Ebitengine 公式サイト](https://ebitengine.org/)
- [GitHub - hajimehoshi/ebiten](https://github.com/hajimehoshi/ebiten)
- [pkg.go.dev - ebiten/v2](https://pkg.go.dev/github.com/hajimehoshi/ebiten/v2)
- [Ebitengine in 2025](https://ebitengine.org/en/blog/2025.html)
- [Ebitengine - Go Language Powered 2D Game Engine (GameFromScratch)](https://gamefromscratch.com/ebitengine-go-language-powered-2d-game-engine/)
- [GitHub - sedyh/awesome-ebitengine](https://github.com/sedyh/awesome-ebitengine)
- [Getting Started With Ebitengine](https://introtogamedev.com/blog/getting-started-with-ebitengine-the-go-game-engine/)
- [Making Games in Go for Absolute Beginners (Three Dots Labs)](https://threedots.tech/post/making-games-in-go/")
- [GitHub - hajimehoshi/guigui](https://github.com/hajimehoshi/guigui)
