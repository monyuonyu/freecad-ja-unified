# 重さと重心

## 何をするか

部品ごとの材質・密度・質量・重心と、まとまりごと・全体の質量と重心を一覧にします（`--mass`）。
部品は設計の検査が見るものと同じ（見えているボディ、ボディの外の形、リンク）で、立体のあるものだけです。
まとまりは、部品が入っているいちばん外のグループか App::Part、無ければラベルの「_」の前（`Motor_1` → `Motor`）です。

材質の分からない部品は鋼（7850 kg/m³）とみなし、その部品の名前を必ず出します。

## 画面での使い方

この一覧（`--mass`・`MassReport`）を出す画面の道具は**ありません**。下のコマンドラインかスクリプトで使ってください。
スクリプトは「☰ メニュー」→「マクロ」や Python コンソールから動かせます。

画面には FreeCAD 本来の「**質量プロパティ**」があります（☰ メニュー →「ツール」、Ctrl+K で「重さ」「重心」）。
ただし計算は別物で、密度は部品の材料（ShapeMaterial）だけを見て、無ければ 1000 kg/m³ とします。
下の `MaterialName`・`Density`・ラベルの材質・`--mass-density` は使いません。`--mass` と数が違うのはそのためです。

## コマンドラインでの使い方

```
FreeCADCmd model.FCStd --mass                              一覧を文で
FreeCADCmd model.FCStd --mass --json                       JSON を標準出力に
FreeCADCmd model.FCStd --mass mass.json                    JSON をファイルにも（一覧は標準出力）
FreeCADCmd model.FCStd --mass mass.json --mass-density map.json
FreeCADCmd tnut.step --mass                                STEP をそのまま開いても
```

map.json（ラベルか名前のパターン、`*` と `?` が使えます。後に書いたパターンが勝ちます）:

```json
{"Frame*": "A6063", "Plate_*": 2700, "Motor*": {"mass": 1.2}, "Pin": {"density": 1410}}
```

値は材質の名前、密度（kg/m³ の数）、`{"mass": kg}`（質量そのもの）、`{"density": kg/m³}`、`{"material": "名前"}`。
`--export-mjcf` の `{"density": {...}, "mass": {...}}` の形もそのまま読めます。知らない材質の名前はエラーで止まります。
パターンは部品そのもののラベル・名前に当てます。入れ物（グループ・App::Part）の名前では中の部品に当たりません。

スクリプトから:

```python
import MassReport
MassReport.set_material(doc.getObject("Plate"), "SUS304")   # 部品に残る（プロパティ MaterialName）
MassReport.set_material(doc.getObject("Cover"), 1200)       # 数なら Density（kg/m³）
rep = MassReport.report(doc)                                # given={"Pin": "POM"} で --mass-density と同じ
print(MassReport.text(rep))
```

`set_material` は知らない材質の名前だと ValueError です。部品に書いたので、ファイルを保存すれば次からも使われます。

## 密度を決める順番

部品ごとに、上から最初に見つかったものを使います（どれを使ったかは一覧の `[...]` と JSON の `from` に出ます）。

1. `--mass-density`（スクリプトでは `given`）のパターン → `指定 Frame*`
2. 部品のプロパティ `Mass`（kg）か `Density`（kg/m³）→ `プロパティ Mass`（リンクならリンク先も見ます）
3. 部品のプロパティ `MaterialName`（`set_material` で付く）→ `MaterialName`
4. 部品の材料（ShapeMaterial）の密度 →`材料（ShapeMaterial）`（FreeCAD の「Default」と 50 kg/m³ 以下は数えません）
5. ラベルに書いた材質の記号（`架台_SUS304`、`Plate A5052-t3`）→ `ラベル`。数字の入った記号だけで、「steel」「POM」のような言葉は拾いません
6. どれも無ければ鋼 7850 kg/m³ → `仮定（材質の指定なし）`

材質の名前（kg/m³、便覧の値。メーカーの資料があればそちらを）:

| 種類 | 名前 |
|---|---|
| 鋼 | steel・SS400・S45C・SPCC・SECC・SGCC・SCM435（7850） |
| ステンレス | SUS304・SUS303・SUS（7930）、SUS316（7980）、SUS430（7700） |
| アルミ | A1050（2710）、A2017（2790）、A5052（2680）、A6061（2700）、A6063（2690）、A7075（2800）、aluminium（2700） |
| 銅・鋳鉄 | C3604・brass（8500）、C1100・copper（8890）、cast iron・FC200（7200） |
| 樹脂 | POM（1410）、ABS（1050）、PC（1200）、PA6（1140）、MC nylon（1160）、PMMA・acrylic（1190）、PE（950）、UHMW-PE（940）、PP（900）、PVC（1400）、PTFE（2170）、PEEK（1320）、PLA（1240）、PETG（1270） |
| その他 | NBR（1000）、rubber（1100）、urethane（1200）、wood（600） |

大文字・小文字は区別しません。日本語の別名も使えます: 鉄・鋼・スチール → steel、ステンレス → SUS304、アルミ → aluminium、
真鍮・黄銅 → brass、銅 → copper、鋳鉄 → cast iron、ジュラコン → POM、アクリル → acrylic、ナイロン → MC nylon、
ゴム → rubber、ウレタン → urethane、木 → wood（英語の aluminum・stainless・iron も）。

## 結果の読み方

```
部品ごと（3 個）:
  Beam_A6063               A6063        2690 kg/m³    1.076 kg  重心 (500, 10, 10)  [ラベル]
  Plate                    SUS304       7930 kg/m³    0.793 kg  重心 (50, 50, 25)  [MaterialName]
  Pin                      steel        7850 kg/m³      30.8 g  重心 (0, 0, 25)  [仮定（材質の指定なし）]
まとまりごと:
  Frame                      2 個    1.869 kg  重心 (309.069, 26.972, 16.364)
  Pin                        1 個      30.8 g  重心 (0, 0, 25)
全体: 1.900 kg（3 個）重心 (304.054, 26.534, 16.504) mm
材質の指定が無く鋼（7850 kg/m³）とした: Pin
```

部品は重い順。0.1 kg より軽いものは g で出します。重心は文書の座標（mm）。`{"mass": kg}` で指定した部品は、密度の欄が
質量 ÷ 体積の値になり、材質の欄は「—」です。

JSON: `parts[]`（`name`・`label`・`group`・`material`・`density`・`from`・`volume` mm³・`mass` kg・`center` mm）、
`groups[]`（`group`・`parts`・`mass`・`center`）、`total`（`mass`・`center`・`parts`・`assumed`: 鋼とみなした部品のラベル）。

## できないこと・注意

- 中身の詰まった立体として体積から計算します。中空の購入品（モーター・電源など）は STEP の形のままだと重く出るので、
  `{"mass": kg}` でカタログの質量を入れてください。
- ねじ山・塗装・配線・接着剤は入りません。部品が重なっていると、重なった分を 2 回数えます（設計の検査で先に確かめてください）。
- 隠した部品・立体でない形（面だけ・線だけ）は数えません。
- 「鋼とみなした」部品が残っていないか、最後の行を必ず見てください。
- はりの強さの目安は材質の表を使う別の計算です（[estimates.md](estimates.md)）。

[freecad-plus の使い方（目次）](help-index.md)
