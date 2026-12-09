# 形式の変換と書き出し

## 何をするか

ファイルを開いて、別の形式で書き出します。形式は**出力の拡張子**で決まります。
`-o` のほかに、モデルから絵・Web ページ・図面・切り出し図などを作るオプションがあります。

`-o` で書けるおもな形式:

| 先 | 中身 |
|---|---|
| STEP・IGES・BREP | 3D の形。STEP と IGES は部品の分かれと色を引き継ぎ、IGES も立体で書きます |
| STL・OBJ・3MF・PLY・OFF・AMF・glTF（.glb・.gltf）・DAE・VRML（.wrl） | 三角形の網（メッシュ） |
| DXF | 上から見た線（DXF の書き出し、R14） |
| DWG | 上から見た平面図（下の「DWG の平面図」） |
| IFC | 建物の要素として |
| PDF | 図面のページ。図面が無い 3D モデルには正面・上面・右側面の図面を作ります |
| SVG | 3D モデルは等角の隠れ線の図、2D の図面はそのまま |
| FCStd | 読んだ文書をそのまま（STEP の色も残します） |
| HTML | ブラウザで回せる 3D（`--export-web` の方が細かく決められます） |

読めるもの: FCStd・STEP・IGES・BREP・メッシュ（STL・OBJ・3MF・PLY・OFF・glTF・DAE）・IFC・DXF・DWG・Jw_cad（.jww・.jws）・SVG など。

- 3D の形式には、ツリーのいちばん上の物を 1 回ずつ書きます（ボディの途中の手順、原点・軸、隠した物は書きません）。
- メッシュを STEP・IGES・BREP にすると、三角形を平らな面にした立体になります（曲面には戻りません）。
- 3D の立体が入った DWG・DXF・Jw_cad を STEP・IGES・BREP にすると、立体だけを書きます。線や面も入れるなら `--with-2d`。

### Jw_cad（.jww）に書く

`-o x.jww` は、DWG と同じ平面図（画層はグループごと、色は物の色）を DXF にしてから、jww-tools の
`dxf2jww` で Jw_cad の図面（データの版 700、Jw_cad 7 以降で開ける）にします。

- 画層は Jw_cad の 16 グループ × 16 レイヤに順に入れ、名前は残します。色はいちばん近い線色に、日本語の文字もそのまま
- 用紙は `--jww-paper`（A0〜A4・2A〜5A、既定 A3）、縮尺は `--jww-scale 1/50`（既定は用紙に収まるいちばん小さい普通の縮尺）。
  図は用紙の真ん中に置きます（設定 Mod/Draft/JWWExportFit を false にすると DXF の原点が用紙の左下）
- `.jws` に書くと図形（部品の記号）になります
- 試験は、公開されている Jw_cad の図面 1,167 本で「読んで書き戻すと 1 バイトも違わない」こと、DXF からの変換で
  図形の 99.8% が同じ場所に戻ることで確かめています。Jw_cad 本体で開いての確認は、これからです

### DWG の平面図

`-o x.dwg` は、3D モデルからでも**上から見た平面図**（mm）を書きます。3D のまま渡すなら `.step` にしてください。
グループごとに画層を作り（入れ子は「設備-機械」）、物の色を付けます。点群は床からの高さの帯
（0.3〜2.5 m と 2.5〜4.5 m）ごとに上から見た輪郭、メッシュは輪郭、画像の板は絵（DWG の横にコピー）になります。
隠した物は書きません。書けなかった物は名前つきで知らせます。
版は R2000（AutoCAD 2000 以降）、画層の名前に日本語があれば R2018 です。
設定は `Mod/Unified/DwgPlan`（帯・格子の大きさなど）と `Mod/Draft/DWGExportVersion`（版の固定）。

### そのほかの書き出し

| オプション | 作るもの |
|---|---|
| `--export-web x.html` | ブラウザで回せる 3D のページ 1 つ（ネット不要、スマホでも）。`--web-exclude`・`--web-simplify`・`--web-small` で軽く |
| `--export-svg`・`--export-pptx`・`--export-polygons` | 隠れ線を消した 2D の図（SVG、PowerPoint のスライド 1 枚、面と線の JSON）。向きは `--view` |
| `--render x.png` | 絵（画面なしで描けます）。`--view iso,front` で向きごとに 1 枚 |
| `--export-drawings x.pdf` | 図面（TechDraw）のページを PDF に。2 ページ目からは `x_<ページ>.pdf`。`--check-layout` で枠からのはみ出しを警告 |
| `--export-plates フォルダ` | 平らな板の原寸の切り出し図: 板ごとに DXF（mm）と SVG（1:1、100 % で印刷）、`plates.json`（厚さ・大きさ・穴） |
| `--export-mjcf x.xml` | MuJoCo のおおまかなモデル（部品ごとの重さ・重心・慣性、接触用の箱、ジョイント）。密度は `--mjcf-density`、見た目のメッシュは `--mjcf-mesh` |

## 画面での使い方

☰ メニュー →「**読み込み・書き出し・印刷**」にあります。

- 「**読み込む…**」: ファイルを今の文書に入れます。開くのは「開く」です。
- 「**3D プリント用（3MF・STL）…**」: 選んだ部品（選んでいなければ全部）を、網を調べてから書き出します。「直してから書き出す…」もあります。
- 「**ほかの CAD へ（STEP）…**」: 選んだ部品（選んでいなければ全部）を STEP に。
- 「**2D（図面の DXF・PDF）…**」: 図面のページを DXF か PDF に（図面が無ければ先に作ります）。
- 「**書き出す…**」: どの形式でも。保存の窓でファイルの種類を選びます。

検索（Ctrl+K）では「書き出す」「エクスポート」「保存の形式」「読み込む」などの言葉で出てきます。
2D の図面やメッシュを開くと、上に帯が出て「押し出して立体にする」「ほかの形式で保存」「立体にする」などが選べます。

`--export-web`・`--export-plates`・`--export-mjcf`・`--export-svg` などは、画面のメニューにはありません（コマンドだけです）。

## コマンドラインでの使い方

```
# 3D の形を渡す・3D プリントへ
FreeCADCmd model.FCStd -o model.step
FreeCADCmd part.step -o part.stl
FreeCADCmd scan.stl -o scan.step            # 平らな面の立体になる

# 図面
FreeCADCmd model.FCStd -o plan.dwg          # 上から見た平面図
FreeCADCmd drawing.jww -o drawing.dwg       # Jw_cad を DWG に
FreeCADCmd plan.dwg -o plan.jww              # DWG を Jw_cad に
FreeCADCmd model.FCStd -o plan.jww --jww-paper A3 --jww-scale 1/50
FreeCADCmd model.dwg -o model.step          # DWG の 3D の立体だけ
FreeCADCmd model.dwg -o model.step --with-2d
FreeCADCmd model.FCStd -o model.pdf         # 図面が無ければ 3 面図を作る

# 見せる・作る
FreeCADCmd model.FCStd --export-web out/model.html --web-small 40
FreeCADCmd model.FCStd --export-svg front.svg --view front
FreeCADCmd model.FCStd --export-pptx model.pptx
FreeCADCmd model.FCStd --render out/view.png --view iso,front
FreeCADCmd model.FCStd --export-drawings out/sheet.pdf --check-layout
FreeCADCmd model.FCStd --export-plates cut/
FreeCADCmd model.FCStd --export-mjcf robot.xml
```

ランチャーを入れていれば `FreeCADCmd` の代わりに `freecadcmd-plus` で同じことができます（[update.md](update.md)）。
出力先のフォルダが無ければ作ります。進行と秒数は標準エラーに出ます（`--quiet` で消せます）。

## 結果の読み方

- `-o` がうまく書けたときは、標準エラーに `書き出した: out.step（1.2 MB）` と 1 行出て（`--quiet` では出ません）、
  終了コード 0 です。標準出力には何も出ません。形式が持てない物を落としたときは、
  その旨を 1 行で知らせます（例: `scan.step: the mesh 'scan' (524 triangles) is written as a solid of 140 flat faces ...`、
  `a.step: the 3D solids only; 40 2D objects of the drawing ... left out, --with-2d writes them too`）。
- DWG は `DWG plan (2D, seen from the top; ...): written: shapes 3` と、画層ごとの数を出します。
- PDF・SVG は何を作ったかを 1 行で（`m.pdf: a drawing made for the model: front, top and right views at 1 : 2, ...`）。
- ほかの書き出しは `Wrote out/model.html`、`Wrote 1 plates to cut (plates.json)`、
  `Wrote robot.xml: 3 bodies, 0 joints` のように書いたファイルを出します。
- 失敗は標準エラーに 1 行で、終了コード 1 です:
  - `File format not supported: x.xyz`（書けない形式）
  - `Export failed: x.stl: it was written without triangles: ...; the file was removed`
    （書けたが中身が空・形が無い・立体が消えた。ファイルは消します）
  - `--export-drawings: No drawing page in model.FCStd`（図面のページが無い）

## できないこと・注意

形式の組ごとに何が残り何が落ちるかは、[変換の地図（0.9.15 の実測）](https://github.com/monyuonyu/freecad-plus/blob/main/docs/conversion/matrix-0.9.15.md)にあります。
地図は 0.9.15 の時点のもので、その後に次の点を直しました: `-o` が形を二重に書く、メッシュ → STEP、
IGES を立体で、FCStd・PDF・SVG・glTF・VRML への書き出し、glTF・IFC・R2013 以降の DWG の 3DSOLID の読み込み、
空のファイルを書いて成功とする。

地図のおもな行（0.9.15 の時点）:

| 元 | よく残る先 | 落ちるもの |
|---|---|---|
| STEP・BREP | BREP・STL・OBJ・3MF・HTML | DAE は単位が誤り（下） |
| メッシュ（STL・OBJ・3MF・PLY） | ほかのメッシュ・HTML・DWG（輪郭） | 部品の名前、色 |
| DXF・DWG の 2D | DWG・STEP（線） | 寸法、DXF への画層名、メッシュへの線 |
| DWG の 3D（3DSOLID） | STEP・STL | DXF・DWG に書くと線になる |
| Jw_cad | DWG・DXF・STEP（線） | 塗りは輪郭の線に |

今も残る注意:

- **Jw_cad へは書けません**（読むだけ）。Jw_cad の相手には DXF か DWG で渡してください。
- `-o x.dxf` の画層名は物の名前になります（グループの名前にしたいときは DWG に）。
- 寸法は DXF・DWG に書きません。DWG では `NOT WRITTEN:` の行に名前が出ますが、DXF では黙って落ちます。
- DAE は数値が mm なのに単位を m と書きます（ほかのソフトでは 1000 倍）。
- 2D の図面をメッシュにすると、閉じた輪郭だけが板の三角形になり、線は書けません（そう知らせます）。
- DWG・DXF は 3D モデルを上から見た図にします。3D のまま渡すなら STEP です。
- 色を引き継ぐのは、FCStd に保存された色と、STEP から読んだ色です。STL・PLY などメッシュの多くは色を持てません。
- `--export-drawings` は図面のページがある文書だけです（無ければ `-o x.pdf` で図面を作れます）。
- `--export-mjcf` はおおまかなモデルです。材質が無い部品は鋼（7850 kg/m³）とみなし、名前を出します。

[freecad-plus の使い方（目次）](help-index.md)
