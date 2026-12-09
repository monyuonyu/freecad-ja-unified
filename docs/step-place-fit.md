# メーカーの STEP を調べて置き、収まりを確かめる

## 何をするか

メーカーの STEP は、軸の向きも原点も品物ごとにばらばらです。回し方を試しながら探すと、T ナットが溝の中で
90° 回ったまま壁に食い込んでいても気づかないことがあります（試作で使ったときの報告）。ここでは次の 4 つを使います。

- `--step-info`: STEP（IGES・BREP も）の外形・主軸・円筒面・向きごとの平面・取付面の候補を、面の名前（`Face12`）つきで出す
- `--place`: 「この面をこの面に、この軸をこの軸に」と書いて置く。いちばん小さい回転を選び、残りの誤差を出して保存する
- `--fit-check`: 思ったとおりに収まっているか（接触・すきま・食い込み）を、向かい合う面と円筒ごとに出す
- `--snap`（画面では「密着させる」）: 部品を相手に触れるまでまっすぐ動かす。食い込ませない

## 画面での使い方

画面から使えるのは「**密着させる**」だけです。STEP の一覧・面と軸で置く・収まりの確認には画面の道具が無いので、
下のコマンドラインかスクリプトで使ってください（クリックで面を合わせるなら「くっつける」「軸をそろえる」があります）。

「密着させる」の場所: 上の道具の列、部品を 2 つ選んだときにそばに出るバー、Ctrl+K で「密着」「すき間をなくす」
「めり込みを直す」など。

1. 動かす部品を選び、次に触れさせる相手を選ぶ（2 つ選んだときだけ押せます）
2. 「密着させる」を押す。いちばん近い向きにまっすぐ動き、相手に触れたところ（0.01 mm 以内）で止まります
3. 向きを決めたいときは、動かす部品の**平らな面**を選んでおく。その面の外向き（ふたの下の面なら下向き）に動きます
4. 重なっているときは、いちばん短い向きに外へ出して、触れたところで止めます

回さずに動かすだけです。ボディの中の形を選ぶとボディごと動きます。元に戻すは 1 回で戻ります。
結果はレポートと下のステータスバーに 1 行で出ます（例: `Lid を -Z へ 10.000 mm 動かして Box に触れさせた`）。

## コマンドラインでの使い方

```
FreeCADCmd --step-info tnut.step                  一覧を文で
FreeCADCmd --step-info tnut.step -o tnut.json     同じものを JSON のファイルに
FreeCADCmd --step-info tnut.step --json           JSON を標準出力に
FreeCADCmd slot.FCStd --place place.json          置いて保存
FreeCADCmd slot.FCStd --fit-check "TNut,Rail"     TNut を Rail に対して調べる（; で複数、"A,B,C" で B と C に対して）
FreeCADCmd snap.FCStd --snap "Lid,Box,-Z;Block,Box"   Lid を -Z へ、Block はいちばん近い向きへ。保存する
FreeCADCmd snap.FCStd --snap "Lid,Box,0,0,-1"     向きは数 3 つでも
```

place.json（並べた順に置きます。`{"place": [...]}` や 1 つだけの `{...}` でもかまいません）:

```json
[{"object": "TNut", "face_on": ["TNut.Face1", "Rail.Face4"],
  "parallel": ["TNut.Edge2", [1, 0, 0]], "ref": "center", "at": [30, 10, 0],
  "fit": ["Rail"]}]
```

| キー | 中身 |
|---|---|
| `object` | 置く部品（ラベルか名前）。必須。ボディの中の形ならボディが動く |
| `face_on` | `[自分の面, 相手の面]`。どちらも平らな面。法線を向かい合わせ、面どうしを重ねる |
| `axis_to` | `[自分の軸, 相手の軸]`。2 本を 1 本の線にそろえる（向きは逆でもよい） |
| `parallel` | `[自分の辺・軸, 相手の辺・軸・向き]`。向きだけ平行にし、線の位置は合わせない（溝に沿わせる T ナット）。`axis_to` と一緒には使えない |
| `offset` | `face_on` の面のすき間 mm（既定 0）。負なら沈める |
| `ref` | 部品の基準の点: `"center"`（部品の外形の箱の中心）、部品の頂点・面・円・軸（`"TNut.Face3"`）、点 `[x, y, z]`。既定は `face_on` の自分の面の中心（無ければ軸の上の点） |
| `at` | 拘束で決まらない分（溝に沿った位置など）で、`ref` をできるだけ近づける点 `[x, y, z]`。既定は相手の面の中心（`face_on` があるとき）、無ければ今の位置 |
| `fit` | 置いた後に `--fit-check` する相手 `["Rail"]` |

面・辺は `"ラベル.Face3"` か `"名前.Face3"`（入れ物の中なら `"Asm.Nut.Face3"`）。軸に使えるのは円筒・円錐の面、
円・円弧の辺、直線の辺、丸い穴のある平らな面（いちばん大きい円）、`{"point": [x, y, z], "dir": [x, y, z]}`。
`[1, 0, 0]` のような数 3 つは原点を通る向きなので、`parallel` の相手に使い、`axis_to` には `{"point", "dir"}` を使ってください。
知らないキーがあると、そう言って終了コード 1 で止まります。

スクリプトから:

```python
import StepTools, MatePlace
nut = StepTools.insert("tnut.step", doc, "TNut")      # 同じファイルは 1 回だけ読む（StepTools.cache_info()）
print(StepTools.text(StepTools.info("tnut.step")))
r = MatePlace.place(pin, face_on=("Pin.Face2", "Block.Face3"), axis_to=("Pin.Face4", "Block.Face7"))
print(MatePlace.place_text(r))
print(MatePlace.fit_text(MatePlace.fit_check(pin, [block])))
print(MatePlace.snap_text(MatePlace.snap(lid, box, "-Z")))
```

## 結果の読み方

`--step-info`: 外形、体積と重心、主軸（慣性の主軸。1 が長手。`+Z` のように軸に沿えば名前つき。長さは主軸に沿った外形）、
円筒面（`穴`・`軸`、直径・長さ・軸の向き・始点・面の名前）、平面（法線の向きごとの面の数と面積）、
取付面の候補（広い面 4 つと、穴のある面）。
JSON のキーは `size`・`box`・`volume`・`center_of_mass`・`principal_axes`・`cylinders`・`planes`・`mounting`。

`--place`:

```
TNut: 120° 回して (30, 10, 10) 動かした
  残りの誤差: 面の角度 0°・面の距離 0 mm、向きの角度 0°
  拘束で決まらないもの: 面に沿った位置
```

残りの誤差が 0 でなければ「（2 つの拘束が合わない）」と付きます。そのときは面を正確に守り、軸をできるだけ近づけています。
`--json` では `placed[]` に `rotation_deg`・`move`・`residual`・`ok`・`free`・`placement`（`base`・`axis`・`angle_deg`）・`fit`、
保存したファイルは `saved`（保存しなかったときは `null`）。

`--fit-check`: 部品の組ごとに `接触`・`すきま`・`食い込み` と、はめ合う面の行です。

```
TNut と Rail: 食い込み（488 mm³ 食い込む、深さ 6 mm）
  面 Face2 ⇔ Face9: 食い込み 7 mm（向かい合う面積 12 mm²）
  円筒 Face4 ⇔ Face7: Ø6、ぴったり
```

平らな面は 2 mm 以内に向かい合う面（`すきま`・`接触`・`食い込み`）、円筒は同じ軸の上の穴と軸（半径のすきま、負なら
`しめしろ`）。JSON の `fit[]` は `verdict`・`penetration_volume`（mm³）・`penetration_depth`（食い込んだ所の一番薄い向きの厚さ）・
`gap`・`mating[]`（`a`・`b`・`kind`: plane / cylinder・`gap`・`area` か `diameter`）。**食い込みがあると終了コード 1** です。

`--snap`: `Lid を -Z へ 10.000 mm 動かして Box に触れさせた（すき間 0.000 mm、食い込み 0.000 mm³）`。
すでに触れていれば `はもう Box に触れている`。JSON は `snapped[]`（`move`・`distance`・`direction`・`gap_before`・`gap_after`・
`overlap_before`・`overlap_after`）。

## できないこと・注意

- `--place`・`--snap` は開いた .FCStd に**上書き保存**します（STEP を直接開いたときは保存しません）。先にコピーを
  取ってください。保存のときに設計の検査が 1 行出ます。
- 食い込みが見つかったとき（`fit` や `--fit-check`）は**保存しません**。終了コードが 1 になり、ファイルは元のままです
  （「食い込みがあるので保存しなかった」と出ます。JSON では `saved` が `null`、`not_saved` が `penetration`）。
- 1 回の実行で `--place` → `--snap` → `--fit-check` の順に動きます。
- `--step-info` の面の名前は、ファイルを読んだそのままの形（`StepTools.insert`）の名前です。別の読み込み方で部品が分かれたら
  文書の中で確かめてください。
- `face_on` は平面どうしだけ。円筒どうしの当たりは `axis_to` と `--fit-check` の円筒の行で見ます。
- 「密着させる」は回しません。どこか 1 点が触れたら止まるので、すでに穴に軸が触れていると動きません。
- `--fit-check` の探す範囲（2 mm）と許容差（0.01 mm）はコマンドラインでは変えられません（スクリプトの `search`・`tolerance`）。
- ほかの部品をまとめて調べるのは設計の検査です（[design-check.md](design-check.md)）。

[freecad-plus の使い方（目次）](help-index.md)
