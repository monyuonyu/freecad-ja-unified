# freecad-ja-unified 0.9.15 のコマンドラインでの形式変換 — 実測の地図

> 0.9.15 の時点の調べ。直したあとの表は 0.9.16 で足す。

測定日 2026-12-08。対象は配布版 `~/opt/freecad-ja-0.9.15/squashfs-root/AppRun freecadcmd IN -o OUT`。
ソースは一切変えていない（調べるために読んだだけ）。

- 入力はすべて自作（合成）。会社のファイルは使っていない。Jw_cad は jww-tools の `tests/data` の試験用図面だけ、3D 入りの DWG/DXF は LibreDWG の `test/test-data/example_*`。
- 変換 777 回（入力 37 種 × 出力 21 種）。どれも 3 GB の上限と 300 s の時間切れの中で動かした。**上限や時間切れで止まったものは 0 件**。かかった時間は中央値 3.7 s、最長は example_2000.dwg→IFC の 59 s。
- 出力は 2 つの方法で確かめた。(1) FreeCAD の GUI 側の読み込み（File > Open と同じ）で読み戻して、ソリッド数・体積・面積・bbox・三角形の数・水密かどうか・色・名前・画層・文字・寸法を数えた（`probe.py`）。(2) FreeCAD を通さずにファイルの中身を直接数えた（`filescan.py`: STEP の COLOUR_RGB と PRODUCT、DXF/DWG の実体・画層・$INSUNITS・コードページ、3MF/AMF/IFC/glTF/DAE の中身など。DWG は同梱の dwg2dxf で DXF にしてから数えた）。
- 測り直すときは `python3 run_matrix.py all`。途中の段だけなら `make | convert | probe | scan | classify` を指定する。生データは `results/`（`conv.json` 終了コードとメッセージ、`probe.json` 読み戻し、`scan.json` ファイルの中身、`matrix.json` と `matrix_evidence.md` マスごとの根拠）。

## 1. 形式の一覧（読む・書く・担当モジュール）

「登録」は `FreeCAD.getImportType()` / `getExportType()` の結果（全部は `formats_registered.txt`）。「CLI」の欄は freecadcmd で実際に試した結果。

| 形式 | 読む（登録） | CLI で読めるか | 書く（登録） | `-o` で書けるか | 実測で分かったこと |
|---|---|---|---|---|---|
| FCStd | FreeCAD | ○ | —（未登録） | × `File format not supported` | `-o x.FCStd` が使えない |
| STEP (.step/.stp) | Import | ○ 名前は残るが**色が落ちる** | Import | ○ | 色が書かれない。中間フィーチャや部品が**二重に入る**（§3 の a） |
| IGES | Part | △ 面のまま（ソリッドにしない） | Part | ○ **面だけ** | ソリッドで書けない（STEP→IGES でソリッド 0、面 11） |
| BREP | Part | ○ | Part | ○ | 一番素直。名前も色も持たない形式 |
| STL | Mesh | ○ | Mesh, Fem | ○ | Fem の次に Mesh を試す作りで正しく書ける |
| OBJ | Mesh, importers.importOBJ | ○ | Mesh, importers.importOBJ | ○ mtl なし | 色・部品名なし（部品は `asm_step__to001` のような名前） |
| 3MF | Mesh | △ 3 つの object が 1 つのメッシュにまとまる | Mesh | ○ 色なし | 単位 millimeter は正しい |
| PLY / OFF | Mesh (+Points) | ○ | Mesh | ○ | 色なし |
| AMF | **未登録** | × | Mesh | ○（zip の AMF） | 書けるが読めない |
| glTF / GLB | ImportGui | × `Cannot load Gui module in console application` | ImportGui | × 同じ | App 側の Import にリーダとライタ（ReaderGltf/WriterGltf）があるのに登録が ImportGui だけ |
| DAE (Collada) | importers.importDAE | ○ | importers.importDAE | ○ **単位が誤り** | `<unit meter="1.0">` と書いて数値は mm → 他のソフトでは 1000 倍。2D の文書では例外で落ちる |
| IFC | nativeifc.ifc_import | ！ 何も読まれない（part.ifc から何を作っても空） | importers.exportIFC | ○ | IFCFACETEDBREP で書く。原点・軸・平面まで要素になる。メッシュからは形のない IFC |
| DXF | importDXF（C++ の読み込み） | ○ ただし **R2000 の `\U+XXXX` を解かない** | importDXF → Import.writeDXFObject（R14） | ○ **日本語が化ける** | 画層名はオブジェクト名になる、DIMENSION は落ちる、$INSUNITS（inch）は正しく mm にする |
| DWG | importDWG（dwg2dxf → importDXF） | ○（R2013 以降の 3DSOLID/REGION は落ちる。警告は出る） | importDWG（DwgPlan → dxf2dwg） | ○ R2000/R2018 | **画層がすべて "0"**、DIMENSION は落ちる。日本語の文字は正しい |
| JWW / JWS | importJWW（jww2dxf） | ○ | **なし** | × `File format not supported` | Jw_cad へ書く手段は無い（jww-tools も jww2dxf だけ） |
| SVG | importSVG | ○。ただし**FreeCAD が自分で書いた SVG は読めない**（`unbound prefix`） | importSVG | 3D の文書からは × `'NoneType' object has no attribute 'RootNode'` | `--export-svg` なら書ける（part/asm で確認） |
| PDF | — | — | —（未登録） | × | `--export-drawings` は TechDraw のページがある文書だけ（無いと exit 1 で知らせる） |
| VRML (.wrl) / .iv | GUI だけ | × | GUI だけ | × | Mesh の C++ は VRML を書けるのに登録されていない |
| HTML (WebGL) | — | — | importers.importWebGL | ○ 3D は書ける、2D の文書では例外 | `--export-web` は別の道（今回は未測定） |

ほかにも登録はある（CSG/SCAD、OCA/GCAD、SHP、SH3D、3DS、E57/PCD/ASC の点群、FEM の INP/UNV/VTK/MED/Z88 など、XLSX、PLMXML、ASMT、STPZ）が、今回は測っていない。

## 2. 変換の行列

印: ◎ 完全 / ○ 形は残るが一部欠ける / △ 大きく欠ける（警告は出る） / × できない（exit 1） / ！ 黙って失う（exit 0 なのに欠ける）。
印の後ろの英小文字が理由で、意味は表の下にある。判定は「その形式に入れられるもの」を基準にした。STL に色が無いのは欠けとして数えない。
行の名前: part = 穴とフィレットのある箱（PartDesign、ラベル「ブラケット」、上面が赤・穴が青）、asm = App::Part「組立」に 3 部品（配置・回転・色つき。部品名「ベース板」など）、draw2d = FreeCAD の Draft で描いた図面（日本語の画層 2 つ、文字、寸法）、cad2d = 他の CAD が書いたのと同じ形の図面（ezdxf で R2000/R2013/inch。LWPOLYLINE・MTEXT・DIMENSION 入り）、example = LibreDWG の試験図面（3DSOLID と REGION 入り）。

| 元 \ 先 | FCStd | step | iges | brep | stl | obj | 3mf | ply | off | amf | glb | gltf | dae | ifc | dxf | dwg | svg | pdf | wrl | html | jww |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| part.FCStd | ×e | ！ab | △bc | △a | ！at | ！ab | ！ab | ！ab | ！a | ！ab | ×d | ×d | ！bk | ○br | ！ap | △ap | ×f | ×e | ×e | ◎ | ×e |
| asm.FCStd | ×e | ！ab | △bco | ○o | ！at | ！abo | ！abo | ！ab | ！a | ！ab | ×d | ×d | ！abk | ○br | ○p | ○p | ×f | ×e | ×e | ◎ | ×e |
| draw2d.FCStd | ×e | ○u | ○u | ○u | ！j | ！j | ！j | ！j | ！j | ！j | ×d | ×d | ×s | ○u | ！hiy | ○hi | ×f | ×e | ×e | ×s | ×e |
| part.step | ×e | ○b | ！bc | ◎ | ◎ | ○b | ○b | ○b | ◎ | ○b | ×d | ×d | ！bk | ○b | ○p | ○p | ○p | ×e | ×e | ◎ | ×e |
| part_inch.step | ×e | ◎ | ！c | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | ！k | ○ | ○p | ○p | ○p | ×e | ×e | ◎ | ×e |
| asm.step | ×e | ！ab | △bco | ○o | ！at | ！abo | ！abo | ！ab | ！a | ！ab | ×d | ×d | ！abk | ○br | ○p | ○p | ×f | ×e | ×e | ◎ | ×e |
| part.iges | ×e | △c | △c | △c | ○t | ○t | ○t | ○t | ○t | ◎ | ×d | ×d | △kt | ○ | ○p | ○p | ○p | ×e | ×e | ◎ | ×e |
| part.brep | ×e | ◎ | △c | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | △k | ○ | ○p | ○p | ○p | ×e | ×e | ◎ | ×e |
| part.stl | ×e | ×g | ×g | ×g | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | ！k | ！l | ！l | ○p | ×f | ×e | ×e | ◎ | ×e |
| part.obj | ×e | ×g | ×g | ×g | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | ！k | ！l | ！l | ○p | ×f | ×e | ×e | ◎ | ×e |
| part.3mf | ×e | ×g | ×g | ×g | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | ！k | ！l | ！l | ○p | ×f | ×e | ×e | ◎ | ×e |
| asm.3mf | ×e | ×g | ×g | ×g | ◎ | ○o | ○o | ◎ | ◎ | ○o | ×d | ×d | ！ko | ！l | ！l | ○p | ×f | ×e | ×e | ◎ | ×e |
| part.ply | ×e | ×g | ×g | ×g | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | ！k | ！l | ！l | ○p | ×f | ×e | ×e | ◎ | ×e |
| part.off | ×e | ×g | ×g | ×g | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | ！k | ！l | ！l | ○p | ×f | ×e | ×e | ◎ | ×e |
| part.amf | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n | ×n |
| part.glb | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn |
| asm.glb | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn |
| part.gltf | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn | ×dn |
| part.dae | ×e | ×g | ×g | ×g | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | ！k | ！l | ！l | ○p | ×f | ×e | ×e | ◎ | ×e |
| part.ifc | ×e | ×g | ×g | ×g | ！l | ！l | ！lo | ！l | ！l | ！l | ×d | ×d | ！klo | ！lo | ！l | ×x | ×f | ×e | ×e | ×s | ×e |
| part.wrl | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en | ×en |
| draw2d.dxf | ×e | ○u | ○u | ○u | ！jl | ！jl | ！jl | ！jl | ！jl | ！jl | ×d | ×d | ×s | ○u | ○hi | ○hi | ×f | ×e | ×e | ×s | ×e |
| draw2d.svg | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw | ×nw |
| part_top.svg | ×e | ◎ | ◎ | ◎ | ！jl | ！jl | ！jl | ！jl | ！jl | ！jl | ×d | ×d | ◎ | ○u | ◎ | ◎ | ◎ | ×e | ×e | ◎ | ×e |
| cad2d_r2000.dxf | ×e | ○u | ○u | ○u | ！j | ！j | ！j | ！j | ！j | ！j | ×d | ×d | ×s | ○u | ！hiqy | ○hi | ×f | ×e | ×e | ◎ | ×e |
| cad2d_r2013.dxf | ×e | ○u | ○u | ○u | ！j | ！j | ！j | ！j | ！j | ！j | ×d | ×d | ×s | ○u | ！hiqy | ○hi | ×f | ×e | ×e | ◎ | ×e |
| cad2d_inch.dxf | ×e | ○u | ○u | ○u | ！j | ！j | ！j | ！j | ！j | ！j | ×d | ×d | ×s | ○u | ！hiqy | ○hi | ×f | ×e | ×e | ◎ | ×e |
| cad2d_r2000.dwg | ×e | ○u | ○u | ○u | ！j | ！j | ！j | ！j | ！j | ！j | ×d | ×d | ×s | ○u | ！hiqy | ○hi | ×f | ×e | ×e | ◎ | ×e |
| cad2d_r2018.dwg | ×e | ○u | ○u | ○u | ！j | ！j | ！j | ！j | ！j | ！j | ×d | ×d | ×s | ○u | ！hiqy | ○hi | ×f | ×e | ×e | ◎ | ×e |
| draw2d_r2018.dwg | ×e | ○u | ○u | ○u | ！jl | ！jl | ！jl | ！jl | ！jl | ！jl | ×d | ×d | ×s | ○u | ！hiy | ○hi | ×f | ×e | ×e | ×s | ×e |
| example_2000.dwg | ×e | ◎ | △m | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ◎ | ×d | ×d | ×s | ◎ | ○im | ○im | ×f | ×e | ×e | ×s | ×e |
| example_2018.dwg | ×e | △m | △m | △m | △m | △m | △m | △m | △m | △m | ×d | ×d | ×s | △m | ○im | ○im | ×f | ×e | ×e | ×s | ×e |
| example_2018.dxf | ×e | △m | △m | △m | △m | △m | △m | △m | △m | △m | ×d | ×d | ×s | △m | ○im | ○im | ×f | ×e | ×e | ×s | ×e |
| unicode.jww | ×e | ○u | ○u | ○u | ！jl | ！jl | ！jl | ！jl | ！jl | ！jl | ×d | ×d | ×s | ○u | ！hy | ○h | ×f | ×e | ×e | ×s | ×e |
| geometry.jww | ×e | ○u | ○u | ○u | ！j | ！j | ！j | ！j | ！j | ！j | ×d | ×d | ×s | ○u | ○hv | ○hv | ×f | ×e | ×e | ×s | ×e |
| scales.jww | ×e | ○u | ○u | ○u | ！jl | ！jl | ！jl | ！jl | ！jl | ！jl | ×d | ×d | ×s | ○u | ○h | ○h | ×f | ×e | ×e | ×s | ×e |
| basic_v700.jws | ×e | ○u | ○u | ○u | ！jl | ！jl | ！jl | ！jl | ！jl | ！jl | ×d | ×d | ×s | ○u | ○h | ○h | ×f | ×e | ×e | ×s | ×e |

数: ◎ 95 / ○ 116 / △ 32 / ！ 145 / × 389（777 マス）。html の ◎ は「書けて exit 0 だった」ことしか確かめていない。

### 理由（脚注）と測った根拠

マスごとの数値は `results/matrix_evidence.md` に全部ある。ここでは理由ごとにまとめる。

- **a 形が重複する** — `-o` は文書の**全オブジェクト**を書き出すため。part.FCStd→STEP はソリッド 4 個・体積 184 356 mm³（元は 45 309、4.1 倍）。PRODUCT に `ブラケット, Box, Hole, Fillet, X-axis, XY-plane` が並び、Body と中間フィーチャがすべて入っている。STL/OBJ/3MF/PLY/OFF も三角形 2 596 枚・体積 4.1 倍。asm.FCStd→STEP はソリッド 6 個で bbox の幅が 200（元は 100）。App::Part 込みの 3 部品と、**App::Part の配置（x+100）を持たない 3 部品がもう一組**入る。asm.step→STEP/STL/3MF/AMF も 2 倍（AMF は object 6 個）。DXF は線 162 本（BREP からなら 54 本）、DWG は 108 本（Body と Tip の両方が見えている扱い）。
- **b 色が落ちる** — 入力の STEP（GUI から書いたもの）には `red`・`blue` の DRAUGHTING_PRE_DEFINED_COLOUR がある。`-o` で書いた STEP は COLOUR_RGB 0、STYLED_ITEM 0。FCStd から書いても同じ（GuiDocument.xml は手元に残っているのに使われない）。OBJ は mtl なし、3MF/PLY/AMF は色なし、DAE はマテリアル 1 つ、IFC は IFCCOLOURRGB 0。
- **c IGES がソリッドにならない** — 書き出しは面だけ（STEP→IGES を読み戻すとソリッド 0・面 11・シェル 0）。読み込みも面を縫い合わせない（IGES→STEP は面 11・シェル 11・ソリッド 0）。part.iges の行が全部 c なのは、入力の IGES 自体が FreeCAD の書いた「面だけの IGES」だから。
- **d glTF/GLB は CLI で読めず書けない** — `ImportGui: Cannot load Gui module in console application.`（exit 1）。
- **e 書き出し先として未登録** — FCStd・PDF・WRL・JWW は `File format not supported`（exit 1）。メッセージは正直。
- **f SVG が書けない** — `importSVG: 'NoneType' object has no attribute 'RootNode'`（ViewObject が要る）。2D の図面でも 3D でも同じ。part.step→SVG など ○ のマスは、Part の形だけの文書では書けたもの（paths 10）。asm.step・FCStd からは ×。`--export-svg` なら書ける。
- **g メッシュ → STEP/IGES/BREP ができない** — STEP は `Export failed: ... Import: the file was not written`、IGES/BREP は `Part: export: nothing to export, no non-empty shape was given`。exit 1 なので正直ではあるが、なぜダメで何をすればよいかは書かれていない。
- **h 画層名が落ちる・変わる** — DWG に書くと**全部が画層 "0"**（draw2d・cad2d・Jw_cad のどれでも）。DXF に書くと画層名が**オブジェクト名**になる（`Line, Line001, Arc, Shape003, Part__Feature`…）。元の `外形線`・`寸法・文字`・Jw_cad の `00_0` は残らない。
- **i 寸法が落ちる** — DIMENSION が 0 個になる（DWG の DwgPlan は `Dimension: no geometry the DXF writer knows` と知らせる。DXF は黙って落とす）。LWPOLYLINE は LINE に、MTEXT は TEXT にばらされる。
- **j 図面 → メッシュ** — 線は全部消え、閉じた輪郭（円・寸法の矢印・Jw_cad の塗り SOLID）だけが板の三角形になる。それでも exit 0。
- **k DAE の単位** — `<unit name="meter" meter="1.0"/>` と書いて数値は mm（60, 40, 20）。他のソフトでは 60 m の部品になる。FreeCAD 自身はこの単位を読まないので往復すると合ってしまい、気づきにくい。
- **l 空のファイルを exit 0 で書く** — メッシュ → DXF は実体 0 の DXF。メッシュ → IFC は形状表現のない IFCBUILDINGELEMENTPROXY だけ。線だけの図面 → STL は 84 バイト（三角形 0）。part.ifc の行は、IFC の読み込みが CLI で何も作らないため、どの出力も空になる。DWG だけは `DWG: nothing to write ... was not written`（exit 1）と正しく止まる。
- **m 3DSOLID/REGION** — R2000 の DWG は 3DSOLID を読めて、STEP でソリッド 1 個・体積 4 243、STL も体積 4 242 になる。R2013 以降（example_2018 の DWG と DXF）は `DXF: 3DSOLID 2E1 not imported: no ACIS data in the entity (R2013+ keeps it in the ACDSDATA section)` と出てソリッド 0（別のエージェントが直しているところ）。警告は出るが、数十行の `has null shape` の中に埋もれる。DXF/DWG に書き出すと 3DSOLID は線（ARC 3 662 本）になる。IGES の行が △ なのは c と同じ理由。
- **n 読めない入力** — AMF・WRL は読み込みが未登録。glTF は d。
- **o 部品の分かれ・名前が落ちる** — IGES/BREP では 1 つの形にまとまる（形式として仕方ない）。OBJ の部品名は `asm_step__to001`。3MF は FreeCAD の読み込みが 3 つの object を 1 つのメッシュ「ベース板」（164 三角形）にまとめる。
- **p 3D → 2D は上から見た線画** — DwgPlan（DWG）と DXF は上から見た図になる。これは仕様として正直に案内されている（`a plan ..., seen from the top; for the 3D model write .step`）。○ としたのはこのため。
- **q 使われていないブロック定義が原点に出る** — 寸法の矢印のブロック（`BLOCK__CLOSEDBLANK` など）が原点に線として書き出される（cad2d_inch では -25.4 mm まで広がる）。
- **r IFC に原点・軸・平面が入る** — `Origin, X-axis, XY-plane…` が IFCBUILDINGELEMENTPROXY になる。形は IFCFACETEDBREP 1 個で重複はしない（exportIFC は `pruning Fillet` と言う）。
- **s 書き出し側の例外** — 2D の文書から DAE は `'FeaturePython' object has no attribute 'Placement'`、HTML は `cannot access local variable 'mesh'`。example からの HTML は `'NoneType' object has no attribute 'OverrideMaterial'`。
- **t 水密でない** — 重複したメッシュや、面だけの IGES から作ったメッシュは isSolid False。
- **u 図面 → STEP/IGES/BREP/IFC** — 線は残る（cad2d→STEP を Part.read で読むと辺 21 本、幅 101 mm）が、文字・寸法・画層は形式として持てない。注意: 0.9.15 の GUI 側の STEP 読み込みはこの自由曲線を落とす（読み戻すと辺 6 本）。ソースの最新（a97ec4008 "STEP import without merging keeps free curves"）では直っているはずなので、出力の欠けではなく読み込み側の問題として扱った。
- **v Jw_cad の塗り** — geometry.jww の SOLID 159 個は、DXF/DWG では LINE 480 本（三角形の輪郭）に変わる。塗りではなくなる。
- **w FreeCAD が自分で書いた SVG を読めない** — 文字を含む SVG に `freecad:skip="1"` を書くのに `xmlns:freecad` の宣言がない。XML として不正なので `unbound prefix: line 25`。ブラウザで開いても同じ XML エラーになるはず（未確認）。
- **x 正しく止まる** — 書くものが無いと DWG は exit 1 で知らせる。
- **y 日本語の文字化け** — `-o .dxf`（Import.writeDXFObject、R14）は、日本語を UTF-8 で書くのにヘッダでは `$DWGCODEPAGE ANSI_1252` と宣言する。FreeCAD でこれを読み戻すと `æ—¥æœ¬èªž` のように化け（unicode.jww→DXF）、draw2d.dxf では文字が**消えた**（`Unable to process encoding for TEXT/MTEXT '部品図 テスト'`）。R2000 の DXF の `\U+90e8…` は読み込みで解かれず、そのまま次の DXF にも残る（`ABC 123\P\U+4e8c…`）。DWG 経由だと日本語は正しい（importDWG が `_match_codepage` で直しているため）。ただし 4 バイトの字（𠮷）は DWG で `\U+0BB7` に壊れた。

単位について: inch の STEP（CONVERSION_BASED_UNIT 'INCH'）は正しく mm にした（bbox 60×40×20、体積の差 3e-9）。inch の DXF（$INSUNITS=1）も幅 100 mm に直した。出力は STEP・DXF・DWG・3MF・AMF のどれも mm と書く。**単位が誤っていたのは DAE だけ**（k）。

## 3. 直すべき穴（よく使う変換の順）

### 1. `-o` が文書の全オブジェクトを書き出す → 重複・位置ずれ（a, t, 一部の r）
- 影響: **FCStd→STEP（CATIA などへ渡す一番多い使い方）**、FCStd/STEP→STL/3MF（3D 印刷）、STEP→STEP、組立の STEP→メッシュ。どれも exit 0 で黙って起きる。PartDesign では Body・Box・Hole・Fillet の 4 個（体積 4.1 倍）。組立では **App::Part の配置を持たない部品がもう一組**入り、その組は 100 mm ずれた位置にある。
- 原因: `src/App/Application.cpp` の `processCmdLineFiles()` の書き出し（3740 行付近）が `mod + ".export(App.ActiveDocument.Objects, ...)"` と全オブジェクトを渡している。GUI ではユーザーが選んだ一番上のオブジェクトだけが渡されるので、各書き出し器はそれを前提にしている。
- 直し方: 渡すのを「一番上で、見えているもの」に絞る。`doc.RootObjects` から Origin や OriginFeature、隠れたもの、Body の中のフィーチャ（`getParentGeoFeatureGroup()` が Body）を除き、App::Part と Body はひとまとまりとして渡す。Python の小さな関数（例えば `Unified` に `export_roots(doc)`）にして、C++ からはそれを呼ぶ。DwgPlan はすでに見えているものだけを使うので、同じ選び方に合わせる。

### 2. メッシュ → STEP/IGES/BREP ができない（g）
- 影響: STL/OBJ/3MF→STEP は「メッシュからソリッドへ」でよく頼まれる。今は exit 1 で、出るのは `Import: the file was not written` だけ。
- 原因: Import.export と Part.export が Mesh::Feature を形として扱わない。
- 直し方: `-o` の B-rep の出力で、Mesh::Feature があれば `Part.Shape().makeShapeFromMesh(mesh.Topology, tol)` → `sewShape()` → 閉じていれば `Part.Solid`（必要なら `removeSplitter()`）を一時的な Part::Feature にして渡す。「三角形 N 枚の多面体ソリッド（曲面ではない）」と 1 行知らせる。閉じていなければ（isSolid False）シェルのまま書き、そう知らせる。

### 3. 色が CLI の書き出しで全部落ちる（b）
- 影響: STEP→STEP、FCStd→STEP/3MF/OBJ/glTF。色の付いた部品を相手に渡すときに困る。
- 原因: `Mod/Import/App/AppImportPy.cpp` の `exporter()`（320〜360 行付近）は、`(obj, colors)` の組で渡されたときにしか色を使わない（getShapeColors は partColor だけを見る）。CLI は裸のオブジェクトを渡す。さらに、GUI の無い STEP の読み込み（ImportOCAF2 の App 側）は色をどこにも残さない。Mesh の 3MF/PLY/OBJ の書き出しは色を書かない。
- 直し方: (1) FCStd の色は KeepGuiData が残している GuiDocument.xml から ShapeAppearance/DiffuseColor を取り出し、穴 1 の `export_roots` で `(obj, colours)` にして渡す。(2) App 側の STEP の読み込みが色を返すようにする（ImportOCAF2 で読んだ色を KeepGuiData と同じ表に入れる）。(3) 3MF は `<basematerials>`、OBJ は mtl を Mesh の書き出しに足す（後回しでよい）。

### 4. DXF/DWG の画層・寸法・日本語（h, i, y, q）
- 影響: STEP→DWG、DWG→DWG（版を変えるだけ）、Jw_cad→DWG/DXF、日本の会社どうしの DXF のやりとりのすべて。
- 原因と直し方:
  - DWG の画層が "0" になる: `Mod/Unified/DwgPlan.py` の `group_path()` は `obj.InList` から Draft の画層を探す。ところが画層の Group は隠しリンクで InList に出ない（実測で `InList []`、`group_path → "0"`）。`importDXF.getGroup()` と同じように、文書の Layer オブジェクトの `Group` に obj が入っているかを調べる（`draftutils.layer` などの既存の関数を使う）。
  - DXF の画層名がオブジェクト名になる: `Mod/Import/App/AppImportPy.cpp` の `writeDXFObject`（676 行）の `layerName = obj->getNameInDocument()`。Draft の画層（無ければ所属するグループ）のラベルにする。
  - 日本語が化ける: `-o .dxf` は R14 で書き、`$DWGCODEPAGE ANSI_1252` と宣言しながら中身は UTF-8。importDWG にある `_match_codepage`（ANSI_932 にして cp932 で書き直す）を DXF の書き出しでも行う。あるいは日本語があれば `\U+XXXX` にする、または R2007 以降で書く。
  - R2000 の DXF の `\U+XXXX` を解かない: `Mod/Import/App/dxf/dxf.cpp` の `GeneralToUTF8` / `UTF8ToUTF8`（`ResolveEncoding` 2673 行の周り）で、画層名と文字の `\U+XXXX`（と `\M+nXXXX`）を解く。AutoCAD が書く R2000〜R2004 の DXF は日本語をこの形で持っていることが多い。
  - DIMENSION: Draft の寸法を DIMENSION（できなければ寸法の線と文字）で書く。今は DXF では黙って落ち、DWG では一覧に出る。
  - 使われていないブロック定義（`_UnreferencedBlocks`）は書き出しから除く。
  - LWPOLYLINE→LINE、MTEXT→TEXT のばらしは、取りこぼしではないが往復で形が変わる。

### 5. glTF/GLB が CLI で読めず書けない（d）
- 影響: Web や AR、Blender へ渡す変換と、glTF を受け取る変換のすべて。
- 原因: `Mod/Import/Init.py` の 39・43 行が glTF を `ImportGui` にだけ登録している。App 側の `Import` には `ReaderGltf`/`WriterGltf` があり、`AppImportPy.cpp` の 221 行と 383 行で glb/gltf を受け付ける。
- 直し方: `FreeCAD.addImportType("glTF (*.gltf *.glb)", "Import")` と `addExportType(..., "Import")` を足す。書き出しは CLI が登録された順に試すので、足すだけで通る。読み込みは `processFiles()` が `mods.front()` しか使わないので、GUI が無いときは失敗したら次のモジュールを試すようにする（STEP も同じ作りにしておくと安全）。

### 6. IGES がソリッドで書けず読めない（c）
- 影響: STEP→IGES（古い CAM や CAE へ渡すとき）、IGES→STEP/3MF（古いデータを印刷用にするとき）。
- 原因: 書き出しが面のモード（`write.iges.brep.mode` = Faces）。読み込みは縫い合わせない。
- 直し方: `Mod/Part/App/Interface.cpp` の IGES の設定で、CLI のときは BRep モードを MSBO（ソリッド）にする（GUI の設定 Part/IGES の「ソリッド」と同じ）。読み込みは、ソリッドが 0 で閉じたシェルになるなら `Part.Solid(Part.Shell(faces))` を試す（`sewShape` のあと isClosed なら）。

### 7. 3DSOLID/REGION（R2013 以降）（m）
- 影響: DWG→STEP（CATIA の人へ渡す）、DWG→STL。R2013 以降が今の DWG の大半。
- 原因: ACIS のデータが ACDSDATA の中の SAB（バイナリ）にあり、`Mod/Part/AcisSat.py` は SAT のテキストしか読まない。**別のエージェントが作業中**なので、今の状態を記録するだけにした（R2000 ではソリッド 1 個・体積 4 243 で ◎）。
- 補足: 警告は出るが、`<Import> ExportOCAF2.cpp(404): ... has null shape` の数十行に埋もれる。null shape の行（Text や Dimension や Layer など、もともと形が無いもの）は数をまとめて 1 行にするとよい。

### 8. 空のファイルを exit 0 で書く（l, j）
- 影響: メッシュ→DXF（線画を期待する人は多い）、メッシュ→IFC、図面→STL。
- 原因: Application.cpp は「ファイルが書かれたか」しか見ていない。DWG だけは DwgPlan が「何も書かなかった」ことを例外にしている。
- 直し方: 書き出し器の後で、形の数を返すか中身を数える（STL なら三角形 0、DXF なら ENTITIES が空）。0 なら DWG と同じく `nothing to write` で exit 1 にする。メッシュ→DXF は DwgPlan の `meshes="outline"` の道（DWG では LWPOLYLINE 1 本が書けている）を DXF の出力にも使う。

### 9. SVG・PDF・FCStd・WRL を `-o` で書けない（e, f, w）
- FCStd: `-o x.FCStd` は `saveAs` を呼ぶだけで済む（STEP→FCStd の変換によく使われる）。
- SVG: 3D の文書なら `PartViews.export_svg`（`--export-svg` と同じもの）に回す。Draft の 2D は、GUI が無くても書けるよう ViewObject を使わない道にする。自分で書いた SVG を自分で読めないのは、`Mod/Draft/importSVG.py` の書き出しのヘッダ（1415 行）に `xmlns:freecad="..."` を足せば直る（`freecad:skip` は `draftfunctions/svg.py` が書いている）。
- PDF: TechDraw のページがあれば `--export-drawings` に回す。無ければ「PDF は図面のページから作ります（--export-drawings）」と案内する。
- WRL: Mesh の C++（`MeshIO` の VRML）は書けるのに `Mesh/Init.py` に登録が無い。`addExportType("VRML (*.wrl)", "Mesh")` を足す。
- JWW は書く手段が無い（jww-tools も読む側だけ）。DXF/DWG で渡すよう案内するのが現実的。

### 10. DAE の単位と例外（k, s）
- `importers/importDAE.py` の export が `<unit meter="1.0">` を書く。数値は mm なので `meter="0.001" name="millimeter"` にする。2D の文書で `Placement` の無いオブジェクトを飛ばす。importWebGL の 2D での `mesh` 未定義も同じ種類の例外。

### 11. その他の読み込み（n, o, IFC）
- AMF は書けるのに読めない（Mesh に AMF の読み込みが無い）。
- 3MF の読み込みは複数の object を 1 つのメッシュにまとめる（asm.3mf: object 3 個 → メッシュ 1 個）。部品ごとに Mesh::Feature を作るとよい。
- IFC: CLI の nativeifc の読み込みは、FreeCAD が書いた IFC からも何も作らない（part.ifc→STL は三角形 0 で exit 0）。nativeifc は形を遅れて読むので、CLI では読み込みの最後に形を作らせる必要がありそう（未確認）。書き出しは形 1 個で正しいが、原点・軸まで要素になり、色は付かない。

## 4. 測り方の限界

- 入力の多くは FreeCAD 自身が書いたもの（STEP・IGES・メッシュ）。他の CAD が書いた STEP/IGES で試すと別の問題が出るかもしれない。特に IGES はソリッド入り（MSBO）の入力を用意できていない。
- 色の読み戻しは、FreeCAD の GUI 側の読み込みと、ファイルの中身を数えることで見た。AutoCAD・CATIA・スライサーで実際に開いてはいない。DXF の文字化けと SVG の `unbound prefix` が他のソフトでも起きるかは、ヘッダや XML の規則から推した結論（FreeCAD での読み戻しでは実測した）。
- html の ◎ は書けたことだけを確かめた。`--export-web`・`--export-plates`・`--export-pptx` は測っていない。
- 判定は `classify.py` の決まりで機械的に出し、怪しいところは手で確かめた（例: 2D→STEP の「幅 1.0」は読み込み側の問題で、出力は正しいと Part.read で確認した）。決まりを変えれば印も変わる。

## ファイル

- `run_matrix.py` — 全体の実行（make / convert / probe / scan / classify）。`fc.sh` は FreeCAD をメモリの上限・時間切れ・使い捨ての HOME の中で 1 つずつ動かす。
- `make_inputs.py`（GUI 込みのスクリプト。part/asm/draw2d とそれぞれの形式）、`make_dxf.py`（ezdxf で他の CAD の DXF を作る。`.venv` に入れた）
- `probe.py`（FreeCAD で読み戻す）、`filescan.py`（ファイルの中身を数える）、`classify.py`（印と理由）
- `read_raw.py`（Part.read で辺の数を見る）、`dbg_layer.py`（DwgPlan.group_path が "0" を返すことの再現）、`list_formats.py` → `formats_registered.txt`
- `inputs/`（入力と `truth.json`）、`out/`（389 個の出力と `out/extra` の `--export-svg`）、`jwwref/`（jww2dxf が直接書いた DXF。Jw_cad の行の基準）、`results/`
