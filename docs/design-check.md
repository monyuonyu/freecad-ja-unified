# 設計の検査と「除外」

## 何を見つけるか

設計の検査は、基板 CAD の DRC のように、モデル全体を規則で一括して調べます。

- 部品どうしの重なり（干渉）、重なりを測れなかった組
- 浮いている部品（ほかの部品にも床にも触れていない）、ねじのかかりが短い
- ファイルから読めなかった形、失敗した手順、空のボディ・使われない手順
- 壊れた形・分かれた形・立体でない形・とても短い辺
- スケッチの拘束の矛盾・重複・不正、図面の寸法・ビューが形を見失った、成り立たないジョイント
- どこにも触れていない部品、土台につながっていない部品の島、ねじがかかっていないねじ（`contact`）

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

### かかりの長さとナット・T ナット

かかりは、ねじ 1 本ごとに軸方向でまとめて測ります（軸や穴が 2 つの面に分かれて描かれていても 1 本として）。
欲しい長さは呼び径の 0.8 倍、穴がそれより短ければ穴の長さです。
相手が**ナットのような部品**（穴が貫通していて長さが呼び径以下）なら、次のように扱います。

- ねじが貫通: かかりはナットの厚さ全部。呼び径の 0.8 倍より薄ければ情報「ナットを貫通」、0.5 倍より薄ければ警告
- 先端がナットの中で止まる: ナットの長さから 1 ピッチ引いた長さに届いていれば情報（残りの長さ付き）、届かなければ警告
- 警告と「中で止まる」の情報には、先端から次の部品（T 溝の底など）までの距離を添えます。
  「ねじを置く」・部品棚のねじなら、そこに収まる一番長い規格の長さを示し、収まる長さが無ければそう書きます

- **T ナット**（ラベルや部品の種類が「T ナット」「Tナット」「T-nut」「ハンマーナット」など、または `FastenerKind` が
  `t_nut`）は、もともと薄いので別の目安です。呼び径の半分以上（M5 で 2.5 mm）かかっていれば**情報**に落とし、
  それより少なければ警告のままです。メーカーの推奨長さで毎回警告になっていたためです（試作で使ったときの報告）。
  警告に戻すには `run(doc, t_nut_warning=True)`、目安は `t_nut_engagement_d=0.5`
- 何も「ねじ」と言っていない部品を**形だけで**ねじと見たとき（押しボタンのピン、光の棒、軸と止め輪など）は、
  かかりが短くても**情報**だけにします。ラベル（`M3×10`、「ボルト」「ねじ」）か部品の種類があれば警告です

穴がねじ部より長く描かれた部品（首まで同じ径で抜いた T ナットなど）には、その部品（リンクなら元の部品）に
`ThreadLength` か `FastenerThreadLength`（mm）を足すと、それをねじ部の長さとして使います。
「ねじを置く」・部品棚の六角ナットには高さが入っています。値は `run(doc, engagement_d=0.8, min_nut_engagement_d=0.5,
nut_like_d=1.0, nut_end_pitches=1.0, tip_clearance_mm=0.5)` で変えられます。

コマンドラインの終わりの文と JSON の `"rule_groups"` に、指摘を「規則 × 部品の組（`B10_3` は `B10` にまとめる）」で
数えた表（件数と一番悪い値）が出ます。1 件ずつの行は同じ規則と組で 3 件まで、残りは件数だけです。

## 触れているか（contact）: 浮いた部品・島・ねじのかかり

重なりの検査は「重なっているもの」しか見つけません。**どこにも触れていないもの**は見つかりません。
試作で使ったときに、相手を付け忘れたインサート、押しピンの下に無いタクトスイッチ、座面から 0.3 mm
浮いたねじの頭 16 本が、重なりの検査では出てきませんでした。`contact` はそれを探します（`all` にも入っています）。

```
# 土台（フレーム F1_*）につながっていない部品とかたまりを出す
FreeCADCmd model.FCStd --design-check contact --ground "F1_*" --design-check-out contact.json

# 触れているとみなす距離を 0.05 mm に。土台を 2 つ指定
FreeCADCmd model.FCStd --design-check contact --contact-tolerance 0.05 --ground Base --ground "Frame*"

# いつもの全部の検査（contact も入る）。警告でも失敗にするなら --strict
FreeCADCmd model.FCStd --design-check --ground "F1_*" --strict
```

- **触れている**: 2 つの部品のいちばん近い所が許容差（`--contact-tolerance`、既定 0.1 mm）より近いこと。
  重なっているもの、片方がもう片方の中に入っているものも触れています。
- 触れている部品どうしをつないで**かたまり**にし、**土台**につながらないかたまりを出します。
  - 1 つだけの部品: 「どこにも触れていない部品」（`contact_floating`）。いちばん近い部品とすき間を出します。
  - 2 つ以上: 「土台につながっていない部品」（`contact_island`）。中の部品と、土台までのいちばん小さいすき間。
- **土台**: `--ground "F1_*"`（ラベルか名前。部品の入ったグループ・Part の名前でもよい。`*` `?` が使える。
  何回でも付けられる）。当てはまる部品が無ければ止まります。付けないときは、**いちばん大きいかたまり**と
  **床（モデルのいちばん低い所）に置いた部品**を土台にし、そう書き出します（標準エラーの行と JSON の `contact.ground`）。
- **ねじのかかり**: ねじの軸がタップ穴・インサート・ナットの穴（呼び径の 0.7〜1 倍で、軸が許容差の中で一致）に
  **2 山以上**（ピッチは締結部品の情報、無ければ並目）入っているかを調べます。入っていなければ
  「**ねじがかかっていない**」（`thread_missing`）。頭が座面に触れていても、ねじが何にもかかっていなければ出ます。
  - 軸は「ねじを置く」の情報（`FastenerShank*`）から。無いねじ（部品棚・Fasteners・ラベルや種類が「ねじ」）は**形から**:
    頭と同じ軸の上にある、いちばん長い円柱の面（呼び径のもの）を軸とします。何も「ねじ」と言っていない部品も、
    形がねじ（立体 1 つ、M サイズの軸、軸の端の片方だけに軸の真ん中の頭、軸が太さ以上に長い）なら調べます。
  - どれで判断したかは JSON の `screws[].by`（`fastener`・`shelf`・`fasteners`・`label`・`shape`）。
    `shape`（形だけ）のものは警告ではなく**情報**です。
  - 「ねじ」と言っているのに軸が分からないもの（ねじ山まで描いた形、立体が 2 つ以上、頭が無い）は推測せず、
    「**判定できないねじ**」として数え、名前を出します（JSON の `contact.screws_unsure`）。
- 部品に数えないもの: 隠した物、立体でない形（面・線）。「ひとつの物」の入れ物（`DesignCheckOneItem`。
  `--board` の基板も）は中の部品をまとめて 1 つの部品とみなします。部品棚・「ねじを置く」の元の形（隠してある）も数えません。
- **除外**: 重なってよい組（`DesignCheckOverlapOK`・`DesignCheckAllowedPairs`・`--ignore-pairs`）は、重なりの検査と
  同じく「互いに支えている」とみなします。それでつながったものは消さずに**除外中**として出し、件数を言います。
  一覧の「この指摘を除外」（`DesignCheckIgnore`）も効きます。`--no-ignore` で除外なしに調べられます。
- 指摘はどれも警告です（`--strict` で終了コード 1）。
- `all` では、同じ部品を重なりの検査の「浮いている部品」（情報、0.001 mm）と `contact_floating`（警告）の
  2 回言わないよう、contact が出した部品の古い「浮いている部品」は出しません（JSON の `floating_merged` に名前）。
  `--design-check interference` だけのときは、これまでどおり「浮いている部品」が出ます。

JSON の `contact`:

| キー | 中身 |
|---|---|
| `tolerance` / `parts` / `clusters` | 許容差（mm）、部品の数、かたまりの数 |
| `ground` | `given`（`--ground` の値）、`parts`、指定が無いときは `largest`（いちばん大きいかたまりの部品数）と `on_floor` |
| `floating[]` | `part`・`gap`（mm）・`nearest`（いちばん近い部品）・`bbox` |
| `islands[]` | `parts`・`gap`（土台までのいちばん小さいすき間）・`nearest`（[島の部品, 土台の部品]）・`bbox` |
| `screws[]` | `screw`・`d`・`engaged`（雌ねじに入っている長さ）・`need`（2 山）・`with`（相手の部品）・`ok`・`by` |
| `screws_unsure[]` | 判定できないねじ: `part`・`by`・`why` |
| `hidden` | 除外が隠している `floating`・`islands`・`screws` の数 |

`issues[]` の各指摘にも `bbox`・`gap`・`nearest`（ねじは `engaged`・`need`・`with`）が付きます。
スクリプトからは `DesignCheck.contact_check(doc, ground=["F1_*"], contact_tolerance=0.1)`（戻り値の `.contact` が上の表）。
500 部品の合成モデルで約 1 秒です（箱で近い組だけを選び、許容差の中に入った所で測るのをやめます）。

## 確保する空間（部品ではない空き）

プラグと電線の曲げ代、手や工具が入る所、扉が開く所など、「空けておく空間」を形で置くときは、その形
（または入れたグループ・Part）に印 `ReservedSpace` を付けます。

```python
import DesignCheck
DesignCheck.mark_reserved_space(doc.getObject("Spaces"))   # グループに付ければ中の全部
```

- **重なりの検査には使います**: 部品が入っていれば「X が確保する空間 Y に入っている」（`interference`）。
- **部品としては扱いません**: 浮き・島（contact）、部品表（`--bom`）、重さ（`--mass`）、組立順、
  STEP・STL などの書き出し（`-o`）には入りません。グループに空間と部品が混ざっていれば、部品だけ書き出します。
- 外した空間の名前は JSON の `contact.reserved_spaces` に出ます。

## 直す動きの提案（重なり・浮き・島）

浮きを直すと重なり、重なりを直すと浮く、の行き来がありました（試作で使ったときの報告: ベルトの内径を
1.084 から 0.489 まで手で詰めた。箱を閉じたらボスとモーターの重なりが 8 件まとめて出た）。
重なり・浮き・島の指摘には、それを直す**動き**が付きます。**提案です。確かめてから使ってください。**

- **重なり**: 片方を、もう片方から出すいちばん短い平行移動。軸の 6 方向に加えて、重なりの面の向き
  （相手の面の上にある面の向きを面積で重みづけしたもの、大きい面 3 つ）と重なりの主軸を試し、
  向きごとに離れる距離を二分法で 0.0001 mm まで詰め、いちばん短いものを選びます。離れたところで
  **触れたまま**止めるので、直したせいで浮くことはありません。ねじのかかり・範囲を決めて許した重なりは
  検査と同じく重なりに数えません。
- **浮き・島**: いちばん近い部品（島は土台のいちばん近い部品）に触れるまでの最短の平行移動（distToShape の点から）。
- **動かす部品**: 土台（`--ground`）でない、動かせる（配置が式・取り付けで決まっていない）、小さい方。

コマンドラインでは JSON の各指摘（`issues[]`、interference では `interferences[]`）に `fix` が付き、
標準エラーに 1 行ずつ出ます。

```
FreeCADCmd model.FCStd --design-check --design-check-out check.json
# design-check: 提案（まだ動かしていない。確かめてから）: Boss1 を +Z へ 2.00 mm 動かすと Motor から離れる
# design-check: 提案（まだ動かしていない。確かめてから）: Lamp を -Z へ 0.40 mm 動かすと Base に触れる
```

| `fix` のキー | 中身 |
|---|---|
| `kind` | `separate`（重なりから出す）か `touch`（触れさせる） |
| `names` / `parts` | 動かす部品の名前とラベル（島は全部） |
| `other` | 離れる・触れる相手 |
| `vector` / `distance` / `direction` | 動き（mm）、その長さ、向き（`+Z` か単位ベクトル） |
| `movable` | 動かせるか（式・取り付けで決まっていれば false） |
| `text` / `suggestion` | 一文の説明と、提案であること（常に true） |

これまでの「直す」の説明は `fix_action` に移りました。重い形が多いと提案に時間がかかるので、
1 回の検査で 60 秒までにしています（超えた分は件数を 1 行で出します）。

スクリプトから:

```python
import DesignCheck
doc = App.ActiveDocument
move = DesignCheck.suggest_fix(doc, "Boss1", "Motor")      # 重なっていれば出す動き、離れていれば触れる動き
issues = DesignCheck.run(doc, suggest_fixes=True)           # 指摘ごとに issue.move
r = DesignCheck.apply_fix(issues[0])                        # 動かす（元に戻す 1 回で戻る）
print("\n".join(r["lines"]))                               # 新しい重なり・浮き、指摘が消えたか
DesignCheck.recheck_moved(doc, ["Boss1"], App.Vector(0, 0, 2))   # 動かさずに、動かしたらどうなるかだけ
```

`apply_fix` は動かしたあと、**動かした部品が関わる組だけ**を調べ直します（重なりは動かした部品と
すべての近い部品、浮きは動かした部品と、前後で触れていた部品）。`new_overlaps`・`new_floating` に
新しく出たもの、`resolved` に指摘が消えたかが入ります。画面では、一覧の重なり・浮きの行を選んで
「**提案どおり動かす**」。同じことをして、その結果を一覧の下に出します。

## 密着させる（触れるまで動かす）

先の部品を後の部品に、**触れるまでまっすぐ**動かします。食い込ませません（すき間が残っていれば、
残りのすき間の分だけ進むことを繰り返し、0.01 mm 以内で止めます。重なっていれば外へ出して触れたところで止めます）。

```
FreeCADCmd model.FCStd --snap "Belt,Pulley"          # いちばん近い向きに。保存する
FreeCADCmd model.FCStd --snap "Lid,Box,-Z"           # 向きを決めて（"Lid,Box,0,0,-1" も同じ）
FreeCADCmd model.FCStd --snap "A,B;C,D" --json       # 複数、結果を JSON で
```

スクリプトからは `MatePlace.snap(obj, target, direction=None)`。画面では 2 つ選んで「**密着させる**」
（道具の列、「部品を置く」のメニュー、2 つ選んだときの帯）。先の部品の平らな面を選んでいれば、その面の外向きに動かします。

## 直線の動き（--sweep-linear）: スライド・長穴

ベルトの張りを取るアイドラーの軸を長穴に沿って 0〜4 mm 引く、4 mm の長穴でモーターの板をずらす、のように、
部品を向きに沿って動かし、**位置ごとに**重なりと浮きを調べます。刻みの数 N と両端（N + 1 か所）で調べ、
重なりも浮きも無い範囲を、端を 0.01 mm まで詰めて出します。文書は変えません。

```
FreeCADCmd model.FCStd --sweep-linear "Idler:+X:0:4"                 # 部品:向き:始め:終わり（mm）。20 刻み
FreeCADCmd model.FCStd --sweep-linear "Motor*:0,1,0:-2:2:8" --design-check-out slot.json
FreeCADCmd model.FCStd --sweep-linear "Idler:+X:0:4" --sweep-video idler.mp4   # 動きを絵に（重なりは赤）
# design-check: 0.0〜3.2 mm は重なり・浮きなし
# design-check: 重なり Idler と Frame: 3.4〜4.0 mm（4 位置）
```

- 部品はラベルか名前（`*` `?`、カンマで複数、入れ物の名前ならその中の部品）。向きは `+X`・`-Y`・`Z`・`dx,dy,dz`。
- 調べるのは、動く部品と他の部品の重なり（ねじのかかり・許した範囲・除外した組・「ひとつの物」は検査と同じ扱い）と、
  浮き（動く部品をひとまとめにして何にも触れていないか、動く部品だけに支えられていた部品が離れていないか。
  許容差は `--contact-tolerance`、既定 0.1 mm）。
- JSON の `sweep`: `positions`、位置ごとの `at[]`（`overlaps`・`floating`・`clean`）、`clean`（`[[始め, 終わり]]`）、
  `hits`、`floating_at`。重なりがどこかの位置であれば終了コード 1（`--sweep` と同じ）、浮きは `--strict` のとき 1。
- `--sweep` の JSON でも書けます: `{"moving": ["Idler"], "direction": [1, 0, 0], "from": 0, "to": 4, "steps": 20}`。
- `--sweep-video out.mp4`: 位置ごとに 1 枚描き、重なった体積を赤く（`--highlight-interference` と同じ）。
  ffmpeg が無ければ GIF、`out.gif` なら GIF、拡張子の無い名前ならそのフォルダに PNG のコマを残します。
  回転の `--sweep`（`"axis"`）にも使えます。絵と動画は `RenderFrames.py`（組立順の確認と共通）で作ります。
- スクリプトからは `DesignCheck.sweep_linear(doc, ["Idler"], "+X", 0, 4, steps=20, video="idler.gif")`。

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

くわしいオプションは `FreeCADCmd --help design-check` と `FreeCADCmd --help contact` にあります（日本語のロケールでは日本語）。

[freecad-plus の使い方（目次）](help-index.md)
