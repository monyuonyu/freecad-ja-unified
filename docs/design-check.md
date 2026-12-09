# 設計の検査と「除外」

## 何を見つけるか

設計の検査は、基板 CAD の DRC のように、モデル全体を規則で一括して調べます。

- 部品どうしの重なり（干渉）、重なりを測れなかった組
- 浮いている部品（ほかの部品にも床にも触れていない）、ねじのかかりが短い
- ファイルから読めなかった形、失敗した手順、空のボディ・使われない手順
- 壊れた形・分かれた形・立体でない形・とても短い辺
- スケッチの拘束の矛盾・重複・不正、図面の寸法・ビューが形を見失った、成り立たないジョイント

重さはエラー・警告・情報の 3 つ。右下のボタンに結果が常に出ます。押すと一覧が開き、行を選ぶと
その部品を選んで画面を寄せ、場所に赤い印が出ます。

## 重なりチェック → 修正 → 再チェック

そのまま貼って使える流れです（`model.FCStd` を自分のファイルに読み替えてください）。出力は JSON です（`--json` は要りません）。

```
# 1. 重なりを調べ、結果を残す（標準出力には件数の 1 行と、部品の組ごとの表）
FreeCADCmd model.FCStd --design-check interference --design-check-out check1.json

# 2. どこが重なっているかを絵で見る（重なった体積だけ赤、ほかの部品は薄く）
FreeCADCmd model.FCStd --render overlaps.png --view iso --highlight-interference

# 3. モデルを直して保存したら、前回と比べる（直った・新しい・残っている）
FreeCADCmd model.FCStd --design-check interference --compare check1.json --design-check-out check2.json
```

件数の行の例: `0 overlaps (12 exclusions hide 83 overlaps, 4,500 mm³)`。
**除外が隠している件数と体積**が必ず付きます。0 件でも、除外で隠れているなら安心しないでください。

部品の組ごとの表（件数・体積の合計・場所の箱）は、`--design-check-out` を付けたときは標準出力、
付けないとき（JSON が標準出力）は標準エラーに出ます。JSON では:

| キー | 中身 |
|---|---|
| `interferences[].bbox`（all では `issues[].bbox`） | 重なりそのものの外形 `[xmin, ymin, zmin, xmax, ymax, zmax]` |
| `groups` | 部品の組ごと（`B10_3` は `B10` にまとめる）: `parts`・`count`・`volume`・`bbox`・`center` |
| `hidden` / `hidden_groups` | 除外が隠している件数・体積と、その組ごとの表 |
| `allowed` | 許したもの: ねじのかかり（`kind: thread`、長さ `length`）と、範囲の中の重なり（`kind: region`） |
| `compare` | `--compare` のとき: `fixed`・`new`・`still`（前回と今回の体積） |

## 範囲を決めて許す（組全体を除外しない）

組全体の除外（`set_allowed_pairs`、`DesignCheckOverlapOK`、`--ignore-pairs` の「A, B」）は、
その組の重なりを**全部**隠します。ねじのために「ねじ × モーター」を除外したら、
ねじの頭がモーターに 22 mm 食い込んでいるのも見えなくなった、という報告がありました（試作で使ったときの報告）。

重なってよい場所だけを、円柱か箱で許してください。**範囲の外の重なりは干渉として出ます。**

```python
import DesignCheck
doc = App.ActiveDocument
# ねじの軸（呼び径 5、点 (30, 0, -12.5) から +Z へ 12 mm）の中だけ許す
DesignCheck.allow_overlap_in(doc, "Screw*", "Motor", cylinder=((30, 0, -12.5), (0, 0, 1), 5, 12))
# 箱で許す
DesignCheck.allow_overlap_in(doc, "Belt", "Pulley", box=(0, 0, 0, 40, 20, 10), note="歯の簡略形状")
DesignCheck.allowed_regions(doc)          # 一覧
DesignCheck.remove_allowed_region(doc, DesignCheck.allowed_regions(doc)[0])   # 取り消し
```

`--ignore-pairs` のファイルでは、行の後ろに `|` と範囲を書きます（その実行だけ）。

```
Screw*, Motor | cylinder 30 0 -12.5  0 0 1  5 12     # 点 x y z、向き x y z、直径、長さ
Belt, Pulley  | box 0 0 0 40 20 10                   # 最小の角 x y z、最大の角 x y z
```

画面では、重なりの行を選んで「**この範囲だけ許す**」。重なりを囲む円柱の面（ねじの軸・穴）が見つかれば円柱、
無ければ重なりの箱が入った状態で開きます。除外中の重なりから開くと「組全体の除外を戻す」も選べます。
記録は文書の `DesignCheckAllowedRegions` で、許した分は一覧に「範囲を決めて許した重なり」として出ます
（その行の「除外を戻す」で取り消し）。古い版の FreeCAD でもファイルはそのまま開けます（範囲は使われません）。

## ねじのかかりは自動で許す

ねじ・ボルトの軸が、相手の部品の**穴**（呼び径より少し小さい下穴）の中で重なる分は、除外しなくても許します。
一覧には「**ねじのかかり**」として長さが出ます（短すぎれば「ねじのかかりが短い」の警告）。

- ねじかどうかは、締結部品の情報（「ねじを置く」の `FastenerKind`・`FastenerShank*`、部品棚、Fasteners）を最初に見て、
  無ければ軸＋頭の形、ラベルや部品の種類（screw・bolt・ねじ・ボルト・`M5x12` など）で判断します。
  「ねじを置く」で置いたねじは、軸の位置・向き・長さ・呼び径をその情報から取ります。ナット・座金は「ねじ」とみなしません。
- 許すのは「軸の円柱（呼び径）× 穴と軸が重なる長さ」の中だけです。**頭や座面が相手に食い込んだ分は干渉**です。
- 穴が無い（開け忘れた）、穴が細すぎる、ねじと判断できない — どれも干渉として出します。

## 除外とは

「わざと」重ねている部品（ロープとアイボルト、溶接した部材など）を、問題として数えないようにすることです。
除外は**ファイルに記録され、消すまでずっと効きます**。記録の場所は 3 つあります。

| 記録の場所 | 何を外すか | 作られ方 |
|---|---|---|
| 物のプロパティ `DesignCheckIgnore` | その物の、ある規則の指摘 | 一覧の「この指摘を除外」（重なり以外） |
| 部品のプロパティ `DesignCheckOverlapOK` | 2 つの部品の重なり | 重なりの「この指摘を除外」、`DesignCheck.allow_overlap(a, b)` |
| 文書の `DesignCheckAllowedPairs` | 一覧の行に当てはまる組の重なり（`*` `?` が使える） | `DesignCheck.set_allowed_pairs(doc, "A, B")` |
| 文書の `DesignCheckAllowedRegions` | 範囲（円柱・箱）の中の重なりだけ | 「この範囲だけ許す」、`DesignCheck.allow_overlap_in(doc, a, b, cylinder=...)` |

コマンドラインの `--ignore-pairs pairs.txt` は、その実行だけの除外です（ファイルには残りません）。

「ひとつの物」の入れ物（`DesignCheckOneItem`、椅子やベッドなど）は除外ではなく作り方の選択です。
中の部品どうしは調べません（`--no-ignore` でも）。一覧の見出しに入れ物の数が出ます。

## 除外を見落とさないために

- 除外が 1 つでもあると、右下のボタンは緑の「検査: OK」にならず、灰色の「**検査: OK（除外 3）**」になります。
  エラー・警告があるときは「… · 除外 3」が付きます。ボタンに指を置くと、何件除外しているかと見直し方が出ます。
- 一覧では、除外した指摘が最後に**灰色で「除外中」**として出ます。見出しに「問題: N 件」と「除外中: N 件」。
- ボタンと一覧の見出しには、**除外が隠している重なりの件数と体積**も出ます（例: 「除外が隠す重なり 83 件・4,500 mm³」）。
- 保存したときにも、除外があれば件数と、隠している件数・体積を知らせます。

## 見直し方・戻し方

1. 右下のボタンを押して一覧を開き、灰色の「除外中」の行を選ぶ（ほかの行と同じく、部品を選んで画面を寄せます）。
2. 行の下に記録の場所が出ます。本当に「わざと」か確かめます。
3. 戻すなら「**除外を戻す**」。ファイルの記録から外し、指摘は検査に戻ります。
   文書の一覧（`DesignCheckAllowedPairs`）の行なら、その行に当てはまる組はすべて戻ります。
4. 全部やり直すなら「**除外をすべて戻す**」。3 つの記録をすべて空にします（「ひとつの物」はそのまま）。

どちらも「元に戻す」1 回で取り消せます。

## 基板と箱（kicad-plus の基板を入れて調べる）

kicad-plus の `kicad-plus mech export board.kicad_pcb` が書く JSON（形は kicad-plus の docs/mech-bridge.md）を
箱のモデルに入れて、1 回のコマンドで調べます。モデルのファイルは変えません（この実行だけ入れる）。

```
FreeCADCmd enclosure.FCStd --board board.mech.json --board-placement 0,0,5,0,0,0 --design-check
```

- 基板は、外形を厚さで押し出した板（穴を開けたもの。部品の足の穴は開けない）と、背の高い部品・コネクタの
  箱です。箱の名前は部品番号なので、重なりは `C1` と `Lid` のように出ます。基板の中どうし（板と部品、部品どうし）は
  「ひとつの物」として調べません。
- `--board-placement x,y,z,rx,ry,rz`: 基板を置く位置（mm）と回転（度。文書の x・y・z 軸のまわりにこの順）。
  省くと 0,0,0,0,0,0（基板の原点が文書の原点、基板の裏面が z = 0）。`0,0,5` のように後ろは省けます。
- 高さの分からない部品（JSON の `unknown_height`、3D モデルも欄 Height も無い）は箱を作らず、名前を 1 行で出します。
  勝手な高さでは調べません。
- `--board` だけでも検査が走ります（`--design-check` を付けたときと同じ all）。

取付穴（`kind` が `mounting`・`edge_cuts`、または `mech import` の形で `kind` の無い穴）ごとに、軸の上（5 mm 以内）の
箱の穴・ボスを探して、ずれを出します。JSON の `board`:

| キー | 中身 |
|---|---|
| `holes[].status` | `ok`（中心のずれ 0.1 mm 以内）・`off`（ずれている）・`none`（軸の上に何も無い） |
| `holes[].offset` | 基板の穴から箱の穴・ボスの中心へのずれ `[x, y]`（**基板の**向きで、mm）と、その長さ `distance` |
| `holes[].feature` | `hole`（穴）か `boss`（ボス）と、その径 `feature_diameter`。穴の開いたボスは両方の径 |
| `holes[].gap` | 軸の向きのすき間（基板の面から穴・ボスまで。0 は触れているか貫いている） |
| `hole_counts` | `ok`・`off`・`none` の数 |
| `boxes` / `no_box` | 箱を作った部品と、高さが分からず作らなかった部品 |

ずれた穴は警告の扱いです（`--strict` で終了コード 1）。画面では「基板を読み込む」で文書に入れ（STEP があれば
隠した参考として一緒に）、動かしてから「基板の取付穴」で同じ表を出せます。スクリプトからは
`BoardMech.add_board(doc, "board.mech.json", placement=...)` と `BoardMech.hole_alignment(doc, board)`。

## 出荷前の最終確認

完成と判断する前に、除外を一切効かせずに一度調べてください。

```
FreeCADCmd model.FCStd --design-check --no-ignore --strict --design-check-out final.json
```

- `--no-ignore`: 除外が無いものとして調べる（記録は消さない）
- `--strict`: 警告でも終了コード 1。`--no-ignore` を付けないときは、除外したものでは失敗にしません
- JSON の `"ignored"` に、除外した指摘（規則・物・記録の場所 `stored`・当てはまった行 `pattern`）が載ります。
  `--no-ignore` を付けないふだんの実行でも、除外があれば件数を 1 行で出します

くわしいオプションは `FreeCADCmd --help` の「設計の検査」の節（日本語のロケールでは日本語）にあります。
