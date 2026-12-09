# 組立順の確認（--assembly-sequence）

部品を決めた順に 1 つずつ置き、そのたびに、**それまでに置いた部品だけ**を相手に調べます。
作業手順書のための、手順ごとの絵と、部品が飛んできて収まる動画も作れます。

```
freecadcmd-plus model.FCStd --assembly-sequence seq.json -o report.json --stills steps/ --video assembly.mp4
freecadcmd-plus model.FCStd --assembly-sequence tree --service "Battery:+X:140"
```

## 手順ごとに調べること

1. **差し込む道筋** — 部品を、向きに沿って動き始めの位置から置く所まで動かしたとき、置いた部品に
   当たらないか。部品が通る体積（動き始めの形と、各面を向きに沿って押し出した立体）で漏れなく調べ、
   当たる部品があれば、向きに沿って少しずつ進めて最初に当たる距離を 0.05 mm まで求めます。
   出すもの: 当たる部品、動き始めからの距離（`travel`）、置く所の手前の距離（`remaining`）。
   面に沿って滑るだけ（電池がケースの床を滑る）は当たりではありません（重なりが 0.01 mm³ 以下）。
2. **ねじの工具** — 「ねじを置く」（Fastener.place）で置いたねじは、頭の上に同軸の円柱を工具として置き、
   置いた部品に当たらないかを調べます。円柱の大きさは呼び径ごとの表（下）で、**概略**です。
3. **支え** — 新しい部品が、置いた部品のどれかに許容差（0.1 mm）より近いか。最初の部品は別。
   離れていれば「支えが無い（浮き）」と、いちばん近い部品とすき間を出します（警告）。
   いまは箱で絞ってから `distToShape` で測る、この機能だけの小さな検査です。設計の検査
   （DesignCheck）の接触の検査を共通に使えるようになったら、そちらに切り替えられます。

置く所ですでに重なっている部品は「置いた所で重なっている」（警告。設計の検査の重なりと同じ）として、
道筋の検査からは外します。ねじがタップ穴にかかっている重なり（ねじ山の輪の体積以下で、頭は重ならない）は
ねじ込みとみなし、その部品に対しては**頭だけ**の道筋を調べます。

## 手順のファイル（JSON か YAML）

```json
{
  "margin": 5,
  "steps": [
    "BasePlate",
    {"part": "Bracket", "direction": "-Z"},
    {"parts": ["六角穴付きボルト*", "平座金*"], "direction": "axis"},
    "Case",
    {"part": "Battery", "direction": "-X", "distance": 60},
    {"parts": ["Lid", "Lid screw*"], "direction": "-Z", "name": "蓋"}
  ],
  "tools": {"M4": [7, 70]},
  "service": ["Battery:+X:60"]
}
```

YAML でも同じ形です（`.yaml`・`.yml`）。手順の並びだけ（`[...]`）でもかまいません。

| 項目 | 意味 |
|---|---|
| `part` / `parts` | 部品のラベルか名前。`*` と `?` が使える。前の手順で取った部品は取らない（最後に `"*"` で残り全部） |
| `direction` | 部品が**入っていく向き**。`-Z`（上から下へ）、`+X`、`[x, y, z]`、`"x,y,z"`、`axis`。既定は `-Z` |
| `axis` | 「ねじを置く」のねじの軸（元の部品の `FastenerShankAxis`）に沿って。ねじごとに 1 手順。頭の側の座金は一緒に、ナットは先の側から |
| `distance` | 動く距離（mm）。既定は向きに沿った大きさ + `margin`（5 mm） |
| `tool` | `{"diameter": 7, "length": 70}` でこの手順の工具、`false` で工具を調べない |
| `support` | `false` で支えを調べない（手で持っておく部品など） |
| `tools` | 呼び径ごとの工具 `{"M4": [直径, 長さ]}` |
| `service` | 取り出しの確認（下の `--service` と同じ書き方） |
| `margin`, `tolerance`, `step` | 動き始めの余裕、支えの許容差（0.1 mm）、道筋を進める刻み（1 mm） |

`--assembly-sequence tree` はファイルなしで、文書のツリーの順に 1 部品ずつ、上から（`-Z`）置きます。
「ねじを置く」のねじは軸に沿って、その座金はねじと一緒に入れます。

## 傾けて・回して入れる（motion）

まっすぐ入らない部品（ヒンジの蓋、引っかけてから倒す板）は、`direction` の代わりに `motion` に動きを順に書きます。
最後の動きが終わった所が、モデルで置いてある位置です。

```json
{"part": "Lid", "motion": [
  {"move": "-Z", "distance": 30},
  {"turn": -25, "axis": "+X", "about": [0, 100, 40]}
]}
```

- `move`: 向きと `distance`（mm）でまっすぐ動く
- `turn`: `about`（モデルの座標の点）を通る `axis` の軸まわりに、角度（度、右ねじの向き）だけ回る
- 部品のいちばん外の点が 1 mm 以下ずつ動くように刻んで重なりを調べ、当たったら 0.05 mm まで詰めます。
  「動き 2（(1, 0, 0) まわりに -25°）の 12.3° の所で 棚 に当たる」のように出ます
- 刻んで調べるので、刻みより薄い物はすり抜けることがあります（まっすぐの動きは形を掃いて厳密に調べます）
- 絵では、動き始めの位置を青で描きます。動画は動きに沿って動きます

## 工具の表（概略）

頭の直径ほどの六角レンチ・ドライバ（六角穴付きボルト・皿ボルト）か、ソケット（六角ボルト）の外径と、
握りまでの長さです。カタログの値ではありません。実際の工具に合わせて `tools` か `tool` で変えてください。

| 呼び | レンチ・ドライバ 直径 | ソケット 直径 | 長さ |
|---|---|---|---|
| M2 | 3.8 | 8 | 50 |
| M2.5 | 4.5 | 9 | 55 |
| M3 | 5.5 | 10 | 60 |
| M4 | 7 | 12 | 70 |
| M5 | 8.5 | 13 | 80 |
| M6 | 10 | 16 | 90 |
| M8 | 13 | 19 | 110 |
| M10 | 16 | 23 | 130 |
| M12 | 18 | 26 | 150 |

## 取り出し（保守）の確認

```
freecadcmd-plus model.FCStd --assembly-sequence tree --service "Battery:+X:140" --service "Fan:+Z"
freecadcmd-plus model.FCStd --service "Battery:+X:140"        手順は調べず、取り出しだけ
```

`部品:向き:距離`。向きは引き抜く向き、距離（mm）を省くと大きさ + 5 mm。ほかの**すべて**の部品を相手に、
当たる部品と、何 mm 引いた所で当たるかを出します。

## 出力

- 標準出力: 手順ごとの要約（`--json` で JSON）。エラーがあれば終了コード 1（浮きは警告）
- `-o report.json`: `steps`（`path.hits`・`path.first_hit`・`tool`・`support`・`final_overlaps`・`issues`）、
  `service`、`not_in_sequence`（順序に無い部品）、`summary`、`outputs`
- `--stills dir`: `step_01.png`…。置いた部品はそのままの色、新しい部品は橙、向きは青い矢印、当たる部品は赤、
  当たった工具は紫。左上に手順の名前（日本語の書体と Pillow があるとき）
- `--video out.mp4`: 1 手順 12 コマ（`--frames-per-step`）、640×480（`--size`）、iso（`--view`）。ffmpeg
  （この FreeCAD に入っているもの、無ければ PATH）で MP4、同じ名前の GIF の方が小さければ GIF も残す。
  ffmpeg が無ければ Pillow で GIF。どちらで作ったかは要約と JSON の `outputs.encoder` に出る
- `--frames-dir d`: 動画のコマの PNG を残す

## スクリプトから

```python
import AssemblySequence as AS
res = AS.check(doc, AS.load_sequence("seq.json"), service=["Battery:+X:140"])
print(AS.summary_text(res.report))
AS.render_stills(res, "steps/", size="640x480", view="iso")
info, frames = AS.render_video(res, "assembly.mp4", frames_dir=None, frames_per_step=12)
```

## 限り

- 回す動きは刻んで調べる（形を掃く厳密な検査はまっすぐの動きだけ）
- 工具は円柱の概略。L 形の六角レンチの曲がりや、回すための空間は見ない
- 置かれていない部品（順序に無い部品）は相手にしない（要約に名前を出す）

[freecad-plus の使い方（目次）](help-index.md)
