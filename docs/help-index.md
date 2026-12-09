# freecad-plus の使い方

freecad-plus が FreeCAD に足した機能の説明です。どのページも「何をするか・画面での使い方・
コマンドラインでの使い方（そのまま貼れる例）・結果の読み方・できないこと」の順に書いてあります。

画面では ☰ → ヘルプ →「freecad-plus の使い方」、または Ctrl+K で「使い方」と打つと、このページが開きます。
コマンドラインでは `FreeCADCmd --help` が短い一覧、`FreeCADCmd --help <話題>` が話題ごとの説明、
`FreeCADCmd --help all` がすべてです（話題の名前は下の表の右の列）。

## 調べる

| ページ | 何をするか | `--help` の話題 |
|---|---|---|
| [設計の検査と「除外」](design-check.md) | 重なり・浮き・壊れた形・成り立たないジョイントなどを規則で一括して調べる。わざと重ねている組の除外、直し方の提案、直線の動き | `design-check`・`contact` |
| [組立順の確認](assembly-sequence.md) | 部品を順に置き、差し込む道筋・ねじの工具の空き・支えを調べる。手順の絵と動画 | `assembly` |
| [配線の経路](cable-route.md) | 部品をよけたケーブルの経路、長さ、曲げ半径、抜き差しの空き | `cables` |
| [基板を箱に入れて調べる](board.md) | kicad-plus の基板を入れて、部品と箱の重なり、取付穴のずれを見る | `board` |
| [目安の計算](estimates.md) | 筐体の温度上昇、はりのたわみ、ねじの抜け、ゆるみ止め、3D プリンタの造形範囲 | `estimates` |
| [重さと重心](mass.md) | 部品ごと・まとまりごと・全体の質量と重心、材質の決まり方 | `estimates` |

## 部品を入れて置く

| ページ | 何をするか | `--help` の話題 |
|---|---|---|
| [部品の棚](parts-shelf.md) | ねじ・ナット・座金（JIS）、アルミフレーム、会社の部品をクリックで入れる | — |
| [部品表と購入の情報](bom.md) | 部品表を CSV に。品番・型番・購入先・URL・単価を部品に持ち、通貨ごとの合計と足りない欄 | `bom` |
| [ねじを置く](fasteners.md) | ボルト・座金・ナットを置き、キリ穴とタップ穴を開ける。JIS の長さ、穴の表と部品表 | `fasteners` |
| [メーカーの STEP を調べて置く](step-place-fit.md) | STEP の形の情報、面と軸で置く、密着させる、収まりの確認 | `step` |

## 書き出す・更新する

| ページ | 何をするか | `--help` の話題 |
|---|---|---|
| [図面を作る](drawings.md) | 3D のモデルから部品図: 中心線、全体・穴の位置・段・長穴の寸法、穴の表の記号、重ならない並べ方 | `drawings` |
| [形式の変換と書き出し](conversion.md) | `-o` で形式を変える、DWG の平面図、ブラウザの 3D、SVG・PowerPoint、図面の PDF、板の切断図 | `export`・`drawings` |
| [変わった分だけ作り直す・変更を見張る](rebuild-watch.md) | 変わった出力だけを作り直す（`--outputs-cache`）、ファイルやスクリプトが変わったら画面に出し直す（`--watch`） | `rebuild` |
| [更新とランチャー](update.md) | 新しい版の確認と取得、`freecad-plus`・`freecadcmd-plus` のランチャー | `update` |

スクリプトから使う関数の一覧は `FreeCADCmd --help scripts`、そのまま貼って使える流れは `FreeCADCmd --help examples` にあります。

## よくある流れ

```
# メーカーの STEP の形を調べる（面の名前つき）
FreeCADCmd --step-info tnut.step

# 設計を調べて、結果を残す（エラーがあれば終了コード 1）
FreeCADCmd model.FCStd --design-check --design-check-out check1.json

# 直したら前回と比べる
FreeCADCmd model.FCStd --design-check --compare check1.json --design-check-out check2.json

# 図面を PDF に（ページが無ければ寸法つきの図面を作る）、絵を PNG に
FreeCADCmd model.FCStd --export-drawings sheet.pdf --check-layout
FreeCADCmd part.step -o part.pdf

# 部品表（品番・購入先・URL・単価と足りない欄）
FreeCADCmd model.FCStd --bom-fields buy.json --bom 部品表.csv
FreeCADCmd model.FCStd --render iso.png --view iso
```

`FreeCADCmd` は、AppImage のランチャーでは `freecadcmd-plus` です（[更新とランチャー](update.md)）。

不具合の報告と変更点の一覧: https://github.com/monyuonyu/freecad-plus
