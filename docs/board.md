# 基板を箱に入れて調べる（kicad-plus の mech export）

## 何をするか

kicad-plus の `mech export` が書く基板の機構データ（`board.mech.json`、形式 `kicad-plus/mech-bridge/1`）を文書に入れ、
箱（筐体）との重なりと、取付穴の位置合わせを調べます。

入るものは 1 つの入れ物（App::Part、ラベル `基板 <名前>`）にまとまります:

- 板: 外形を厚さ（既定 1.6 mm）で押し出し、取付穴・長穴・切り欠きを抜いた形。部品のピンの穴は抜きません
- 部品の箱: 背の高い部品（`背の高い部品`）とコネクタ（`コネクタ`）を外形の箱で。ラベルは部品番号（C1、J1）なので、
  重なりは「C1 ⟷ Lid」のように出ます。高さの分からない部品は箱を作らず、名前を出します
- コネクタの**差し込み空間**（JSON の `connectors[].mating_space`。kicad-plus が系列の表か欄 `MatingSpace` から出す、
  プラグと電線の曲げ代の目安）: グループ `確保する空間（差し込み）` に半透明の青い箱で。**確保する空間**
  （[設計の検査](design-check.md)の `ReservedSpace`）なので、箱の壁や蓋が入れば「X が確保する空間 J1 差し込み空間 に入っている」と出て、
  部品表・重さ・書き出しには入りません
- 高さは kicad-plus 側で、欄 Height が無ければ 3D モデル（STEP、.wrl なら同じ名前の STEP か VRML の座標）から読みます。
  部品の `HeightSource` に出どころが入ります
- 同じ原点で書いた STEP（JSON の `step.file`、JSON と同じフォルダ）があれば、見るためだけに隠して入れます（画面だけ）

座標は JSON のまま（mm、y が上、基板の裏面が z = 0、表面が厚さ）。基板は設計の検査では「ひとつの物」なので、
板と部品の箱どうしの重なりは調べません。

**取付穴の位置合わせ**: 取付穴（`kind` が `mounting`・`edge_cuts`、または無い穴）ごとに、穴の軸から 5 mm 以内にある
箱の丸い穴・ボス（軸が平行な円筒面）を探し、中心のずれ（基板の x・y）と軸の向きのすき間を出します。
ずれが 0.1 mm 以内なら「合っている」です。

## 画面での使い方

「**基板を読み込む**」: 「☰ メニュー」→「読み込み・書き出し・印刷」、または Ctrl+K で「基板」「KiCad」「PCB」。

1. 箱の文書を開いて「基板を読み込む」を押し、`.mech.json` を選ぶ
2. 基板は文書の原点に入ります。部品の箱の数と、取付穴のずれ（何か見つかったとき）が出ます。
   高さの分からない部品があれば「箱を作らなかった部品（高さが分からない）: U3」と出ます
3. 基板（入れ物）を「動かす」「配置」などで置き場所へ動かす
4. 「**設計の検査**」で重なりを、「**基板の取付穴**」（Ctrl+K で「取付穴」「ボス」）で穴の位置を確かめる。
   「基板の取付穴」は文書に基板があるときだけ押せ、文書の中の基板ごとに「合っている 3・ずれている 1・軸の上に何も無い 0」と
   穴ごとの行を出します（レポートにも出ます）

読み込みは元に戻すで 1 回で戻ります。読み込んだ基板は文書に残るので、保存すれば次からもあります。

## コマンドラインでの使い方

```
FreeCADCmd enclosure.FCStd --board board.mech.json --board-placement 0,0,10 --design-check interference --design-check-out check.json
FreeCADCmd enclosure.FCStd --board board.mech.json --board-placement 0,0,10,0,0,90
```

- `--board` はこの実行の間だけ基板を文書に入れて調べます。**ファイルは変えません**（STEP も入れません）
- `--board-placement x,y,z,rx,ry,rz`: 基板を置く位置（mm）と回転（度。文書の x 軸、y 軸、z 軸のまわりにこの順）。
  数が少なければ残りは 0（`0,0,5` は 5 mm 持ち上げるだけ）。既定は 0,0,0,0,0,0。`--board` が無いとエラー
- `--board-shapes step`: 箱の代わりに、JSON と一緒に書いた STEP（`kicad-plus mech export --step`）の立体で調べます。
  基板の板、背の高い部品・コネクタ（JSON の箱の中にある立体を部品番号でまとめる）、残りの小さい部品は
  「ほかの部品（STEP）」1 つ。箱は部品より大きいので、LED に当てた光の棒や押しボタンのピン、モジュールの箱が
  本物の外へ出た分が重なりになっていました（試作で使ったときの報告）。STEP が無ければエラー。
  JSON の `board.shapes` が `step` か `box`、`board.step` に使った STEP。大きな STEP は読むのに時間がかかります
- `--board` だけで `--design-check all` が動きます。項目を絞るなら `--design-check interference` など
- 終了コード: 重なりなどのエラーで 1。取付穴のずれ（`off`）は `--strict` のときだけ 1。「軸の上に何も無い」（`none`）は
  `--strict` でも 1 になりません。数を見てください

スクリプトから:

```python
import BoardMech
board = BoardMech.add_board(doc, "board.mech.json", placement=BoardMech.parse_placement("0,0,10"))
rows = BoardMech.hole_alignment(doc, board)
print(BoardMech.alignment_counts(rows))            # {'ok': 3, 'off': 1, 'none': 0}
print("\n".join(BoardMech.alignment_lines(rows)))
print(list(board.BoardMechSkipped))                 # 箱の無い部品（高さが分からない）
```

`add_board` には JSON のファイルの代わりに、読んだデータ（dict）も渡せます。

## 結果の読み方

設計の検査の 1 行目に穴の数が、そのあとに穴ごとの行が出ます（`--design-check-out` を付けないときは標準エラーに）:

```
Wrote check.json (1 overlaps; board holes: 3 aligned, 1 off, 0 with nothing on the axis)
design-check:   C1 x Lid      1  200  x 50..60, y 20..30, z 25..27
design-check: board: H2 φ3.2: hole φ2.5 of Case, offset x 0, y 0.4 mm (0.4 mm), off
design-check: board: no box for 1 parts of unknown height: U3
```

（日本語の表示では「基板の取付穴: 合っている 3・ずれている 1・軸の上に何も無い 0」
「H2 φ3.2: Case の穴 φ2.5、ずれ x 0・y 0.4 mm（0.4 mm）、ずれている」）

穴の行は、基板の穴の直径、箱のどの部品の穴（`hole`）かボス（`boss`）か、その直径、ずれ（基板の x・y と距離）です。
すき間があれば「軸の向きに 2 mm 離れている」（ボスの上面と基板の裏面の間など）が付きます。基板を支えるもの（すき間 1 mm 以下）を、
遠いふたの穴より先に選びます。

JSON の `"board"`:

| キー | 中身 |
|---|---|
| `file`・`label` | 読んだ JSON と、入れ物のラベル |
| `placement` | 置いた位置と回転 `[x, y, z, rx, ry, rz]` |
| `thickness` | 板の厚さ mm |
| `boxes` | 箱を作った部品番号 |
| `no_box` | 高さが分からず箱を作らなかった部品番号 |
| `hole_counts` | `ok`（合っている）・`off`（ずれている）・`none`（軸の上に何も無い）の数 |
| `holes[]` | 穴ごと: `ref`・`x`・`y`・`diameter`（基板の座標）、`at`（文書での裏面の穴の中心）、`status`、見つかれば `part`・`feature`（hole / boss）・`feature_diameter`・`offset` [dx, dy]・`distance`・`gap`、穴のあいたボスなら `boss_diameter` も |

## できないこと・注意

- 部品は外形の箱です（形そのものではない）。箱が無い部品（高さが分からない）は重なりを調べていないので、名前を見て確かめてください。
- 基板の反りや、部品の足の出っ張り（裏面に出るリード）は入りません。
- 取付穴の相手は、穴の軸から 5 mm 以内で軸が平行な円筒面だけです。四角い穴・角の柱は見つけません。
- 読める単位は mm だけ。外形は `outline.polygons`・`outline.rect`・`board.bbox` のどれかが要ります。
- 「読み込む…」と「開く…」でも `.mech.json` を選べます（種類は「KiCad mech JSON」）。
  名前が `.mech.json` で終わるファイルだけです。`board.json` のような名前や、`rev1.2.mech.json` のように
  ほかに点のある名前は FEM のメッシュとして扱われるので、「基板を読み込む」を使ってください。
- 重なりの直し方の案（「C1 を -Z へ動かす」）は部品の箱だけを動かす案です。直すのは基板ごとの位置か箱の形です。
- 設計の検査の詳しいことは [design-check.md](design-check.md)、STEP の部品を置くのは [step-place-fit.md](step-place-fit.md)。

[freecad-plus の使い方（目次）](help-index.md)
