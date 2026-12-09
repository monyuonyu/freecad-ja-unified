#!/bin/bash
# FreeCAD の CLI の挙動の試験。使い方: run.sh <freecadcmd> [<freecad(GUI)>]
# 例: run.sh ~/freecad-src/build/release/bin/FreeCADCmd ~/freecad-src/build/release/bin/FreeCAD
CMD=${1:?freecadcmd のパス}; GUI=$2
T=$(mktemp -d); cd "$T" || exit 1
pass=0; fail=0
ok()  { echo "  OK   $1"; pass=$((pass+1)); }
ng()  { echo "  NG   $1  ($2)"; fail=$((fail+1)); }
# run <名前> <期待する終了コード> <出力に含むべき文字列 or -> <含んではいけない文字列 or -> -- コマンド…
check() {
  local name=$1 want=$2 must=$3 mustnot=$4; shift 5
  out=$(timeout 120 "$@" 2>&1); code=$?
  if [ "$code" != "$want" ]; then ng "$name" "終了コード $code、期待 $want"; return; fi
  if [ "$must" != "-" ] && ! grep -qF -- "$must" <<<"$out"; then ng "$name" "出力に '$must' が無い"; return; fi
  if [ "$mustnot" != "-" ] && grep -qF -- "$mustnot" <<<"$out"; then ng "$name" "出力に '$mustnot' がある"; return; fi
  ok "$name"
}
printf 'print("RAN")\nraise RuntimeError("boom")\n' > fail.py
printf 'import sys\nprint("name=" + __name__)\nprint("argv=" + repr(sys.argv))\nif __name__ == "__main__":\n    print("MAIN")\n' > argv.py
printf 'import sys\nsys.exit()\n' > exit0.py
printf 'import sys\nprint("BEFORE-EXIT")\nsys.exit(3)\n' > exit3.py
printf 'import sys\nsys.exit("bad input")\n' > exitmsg.py
printf 'print("hello")\n' > hello.py

echo "== freecadcmd: $CMD"
check "例外で終了コード 1"                1 "boom" -            -- "$CMD" fail.py
out=$(timeout 60 "$CMD" fail.py 2>&1); n=$(grep -c RAN <<<"$out")
[ "$n" = 1 ] && ok "例外でもスクリプトは 1 回だけ走る" || ng "例外でもスクリプトは 1 回だけ走る" "RAN が $n 回"
check "トレースバックに行番号"            1 'line 2' -          -- "$CMD" fail.py
check "__name__ が __main__"              0 "MAIN" -            -- "$CMD" argv.py
check "sys.argv が [script, 引数…]（--）" 0 "argv.py', 'a', 'b']" - -- "$CMD" argv.py -- a b
check "-- の後ろはファイル扱いしない"      0 "MAIN" "No such file" -- "$CMD" argv.py -- x.step
check "sys.exit() は 0"                   0 - -                 -- "$CMD" exit0.py
check "sys.exit(3) は 3、直前の print も出る" 3 "BEFORE-EXIT" -                 -- "$CMD" exit3.py
check "sys.exit('msg') はメッセージを出す" 1 "bad input" -      -- "$CMD" exitmsg.py
check "無いファイルは終了コード 1"         1 "No such file" -   -- "$CMD" nonexistent.py
check "スクリプト実行でバナーを出さない"   0 "hello" "(C) 20"   -- "$CMD" hello.py
check "-c のコードは従来どおり"           0 "42" -              -- "$CMD" -c "print(6*7)"
out=$(timeout 60 "$CMD" -c 'import Part; Part.makeBox(1,1,1).exportStep("o.step"); print("ONLY")' 2>/dev/null)
[ "$out" = "ONLY" ] && ok "STEP 書き出しで stdout を汚さない" || ng "STEP 書き出しで stdout を汚さない" "stdout: $(head -c 80 <<<"$out" | tr '\n' ' ')"
check "Part.export に Shape を渡せる"      0 "solids=1" -        -- "$CMD" -c 'import Part; Part.export([Part.makeBox(1,2,3)], "e.step"); print("solids=%d" % len(Part.read("e.step").Solids))'
check "Part.export で書くものが無ければエラー" 1 - -            -- "$CMD" -c 'import Part; Part.export([1, "x"], "n.step")'
# パイプで渡したスクリプト: 空行なしの for、プロンプトやバナーが混ざらない、エラーは 1
printf 'for i in range(2):\n    print("loop", i)\nprint("END")\n' > pipe_ok.py
out=$(timeout 60 "$CMD" < pipe_ok.py 2>&1); code=$?
[ "$code" = 0 ] && [ "$out" = "$(printf 'loop 0\nloop 1\nEND')" ] && ok "パイプのスクリプトを 1 本として実行" || ng "パイプのスクリプトを 1 本として実行" "code=$code out=$(tr '\n' '|' <<<"$out" | head -c 120)"
printf 'print("A")\nraise ValueError("pipe-err")\n' > pipe_ng.py
out=$(timeout 60 "$CMD" < pipe_ng.py 2>&1); code=$?
[ "$code" = 1 ] && grep -q "ValueError: pipe-err" <<<"$out" && ok "パイプのスクリプトの例外は 1" || ng "パイプのスクリプトの例外は 1" "code=$code"
"$CMD" -c 'import Part; Part.makeBox(4,5,6).exportStep("in.step")' >/dev/null 2>&1
check "--output で変換できる"             0 - -                 -- "$CMD" in.step -o out.stl
[ -s out.stl ] && ok "--output の出力ファイルがある" || ng "--output の出力ファイルがある" "out.stl が無い"
check "--output の未対応形式は 1"         1 "not supported" -  -- "$CMD" in.step -o out.xyz123
# 書けない場所: 親がファイルのパス。/nonexistent は root なら作れてしまう（試用レポート 2026-12 の O1: 評価の VM は root）
echo "a file" > afile
check "--output の書き込み失敗は 1"       1 "not written" -    -- "$CMD" in.step -o afile/dir/o.stl
check "--output は無いフォルダを作る"     0 - -                -- "$CMD" in.step -o made/dir/o.stl
[ -s made/dir/o.stl ] && ok "--output の無いフォルダの中に書く" || ng "--output の無いフォルダの中に書く" "made/dir/o.stl が無い"
check "--help に使い方の例と終了コード"    0 "Exit status" -    -- "$CMD" --help
ASM=$(ls "$(dirname "$CMD")"/../share/examples/AssemblyExample.FCStd "$(dirname "$CMD")"/../data/examples/AssemblyExample.FCStd 2>/dev/null | head -1)
if [ -n "$ASM" ]; then
  out=$(timeout 120 "$CMD" -c "import FreeCAD; FreeCAD.openDocument('$ASM'); print('ONLY')" 2>/dev/null)
  [ "$out" = "ONLY" ] && ok "アセンブリを開いても stdout を汚さない" || ng "アセンブリを開いても stdout を汚さない" "stdout: $(head -c 60 <<<"$out" | tr '\n' ' ')"
fi
# 0.9.16 で改名: 前の名前（FreeCAD-ja-unified）の設定は初回にコピーし、前の場所は残し、新しい場所は上書きしない
X=$T/xdg; mkdir -p "$X/c/FreeCAD-ja-unified/v26-3" "$X/d/FreeCAD-ja-unified/Macro"
printf '<?xml version="1.0" encoding="utf-8"?>\n<FCParameters><FCParamGroup Name="Root"><FCParamGroup Name="Mine"><FCText Name="Was">here</FCText></FCParamGroup></FCParamGroup></FCParameters>\n' > "$X/c/FreeCAD-ja-unified/v26-3/user.cfg"
echo 'print(1)' > "$X/d/FreeCAD-ja-unified/Macro/mine.FCMacro"
out=$(XDG_CONFIG_HOME=$X/c XDG_DATA_HOME=$X/d timeout 60 "$CMD" -c "import FreeCAD; print('WAS=' + FreeCAD.ParamGet('User parameter:Mine').GetString('Was'))" 2>&1)
if grep -q "WAS=here" <<<"$out" && [ -f "$X/d/freecad-plus/Macro/mine.FCMacro" ] && [ -f "$X/c/FreeCAD-ja-unified/v26-3/user.cfg" ]; then
  ok "前の名前の設定を新しい場所へコピーする"
else
  ng "前の名前の設定を新しい場所へコピーする" "$(tail -c 120 <<<"$out")"
fi
echo 'print(2)' > "$X/d/freecad-plus/Macro/mine.FCMacro"
XDG_CONFIG_HOME=$X/c XDG_DATA_HOME=$X/d timeout 60 "$CMD" -c "pass" >/dev/null 2>&1
grep -q 'print(2)' "$X/d/freecad-plus/Macro/mine.FCMacro" && ok "新しい場所があれば上書きしない" || ng "新しい場所があれば上書きしない" "上書きされた"
check "-c の例外は 1"                     1 - -                 -- "$CMD" -c "raise ValueError('x')"

# 試用レポート（2026-12-05）の指摘: 英語の設定でも JSON の「mm³」が「?」にならない・拡張子違いを止める・無いファイルは原因だけ
printf 'import FreeCAD as App\nd=App.newDocument("o")\nd.addObject("Part::Box","A")\nb=d.addObject("Part::Box","B")\nb.Placement.Base=App.Vector(5,5,5)\nd.recompute()\nd.saveAs("ov.FCStd")\n' > ov.py
timeout 60 "$CMD" ov.py >/dev/null 2>&1
out=$(LC_ALL=C LANG=C timeout 60 "$CMD" ov.FCStd --design-check 2>/dev/null)
grep -qF "125.0 mm³" <<<"$out" && ok "英語の設定でも JSON の mm³ が化けない" || ng "英語の設定でも JSON の mm³ が化けない" "$(grep -m1 125.0 <<<"$out")"
check "--export-svg に .dxf の名前は止める"  1 "writes SVG, not x.dxf" "Traceback" -- "$CMD" ov.FCStd --export-svg x.dxf
[ -e x.dxf ] && ng "拡張子違いでは何も書かない" "x.dxf がある" || ok "拡張子違いでは何も書かない"
check "無いファイルは原因だけ言って止まる"   1 "No such file: nothere.FCStd" "Traceback" -- "$CMD" nothere.FCStd --design-check

# 試用レポート（2026-12）の指摘: 失敗は 1 行で終了コード 1、検査の名前・ファイルの数・読めなかった形・浮き・DWG
head -c 3000 /dev/urandom > garbage.FCStd
check "壊れたファイルは「開けない」と 1 行"      1 "Could not open garbage.FCStd: not a FreeCAD document" "Traceback" -- "$CMD" garbage.FCStd --design-check
check "知らないオプションは 1 行と候補"          1 "unknown option --design-chek (did you mean --design-check?)" "Allowed options" -- "$CMD" ov.FCStd --design-chek
check "値の無い --sweep はオプションの一覧を出さない" 1 "--sweep' is missing" "Allowed options" -- "$CMD" ov.FCStd --sweep
check "--design-check の知らない名前は止める"    1 "the checks: all, interference, sweep" "Traceback" -- "$CMD" ov.FCStd --design-check bogus
check "--design-check screws はどこで調べるか言う" 1 "thread_fit" "Traceback" -- "$CMD" ov.FCStd --design-check screws
printf 'import FreeCAD as App, Part\nd=App.newDocument("f")\nd.addObject("Part::Feature","A").Shape=Part.makeBox(10,10,10)\nd.addObject("Part::Feature","B").Shape=Part.makeBox(10,10,10,App.Vector(30,0,0))\nf=d.addObject("Part::Feature","F")\nf.Shape=Part.makePlane(10,10,App.Vector(60,0,0))\nd.recompute()\nd.saveAs("feat.FCStd")\nd2=App.newDocument("one")\nd2.addObject("Part::Box","A")\nd2.recompute()\nd2.saveAs("one.FCStd")\nd3=App.newDocument("two")\nd3.addObject("Part::Box","A")\nb=d3.addObject("Part::Box","B")\nb.Placement.Base=App.Vector(30,0,0)\nd3.recompute()\nd3.saveAs("floor.FCStd")\nd4=App.newDocument("sh")\nd4.addObject("Spreadsheet::Sheet","S")\nd4.saveAs("sheet.FCStd")\n' > mk.py
timeout 60 "$CMD" --no-check-on-save mk.py >/dev/null 2>&1
check "ファイルが 2 つなら黙って片方にしない"     1 "One model at a time: 2 files" - -- "$CMD" ov.FCStd one.FCStd --design-check
head -c "$(( $(grep -abo 'A.Shape.brp' feat.FCStd | head -1 | cut -d: -f1) + 200 ))" feat.FCStd > cut.FCStd
check "形を読めなかったファイルはエラー"          1 '"rule": "shape_not_loaded"' - -- "$CMD" cut.FCStd --design-check
check "--design-check interference でも読めなかった形" 1 '"not_loaded": [' - -- "$CMD" cut.FCStd --design-check interference
check "部品が 1 つなら浮きは「調べていない」"     0 '"rule": "floating"' '"severity"' -- "$CMD" one.FCStd --design-check
check "床（いちばん低い所）に置いた部品は浮きでない" 0 '"not_checked": []' '"rule": "floating"' -- "$CMD" floor.FCStd --design-check
check "JSON に調べた規則と秒数"                  0 '"seconds"' - -- "$CMD" floor.FCStd --design-check
check "--design-check-out でファイルに"           0 "Wrote r.json (0 errors" '"summary"' -- "$CMD" floor.FCStd --design-check-out r.json
python3 -c 'import json; json.load(open("r.json"))' 2>/dev/null && ok "--design-check-out の中身は JSON" || ng "--design-check-out の中身は JSON" "r.json が読めない"
check "警告だけなら終了コード 0"                  0 '"warning": 1' - -- "$CMD" feat.FCStd --design-check
check "--strict なら警告でも 1"                   1 '"warning": 1' - -- "$CMD" feat.FCStd --design-check --strict
check "--ignore-pairs の無いファイルは 1 行"      1 "--ignore-pairs: cannot read nope.txt" "Traceback" -- "$CMD" ov.FCStd --design-check --ignore-pairs nope.txt
check "--sweep の無いファイルは 1 行"             1 "--sweep: cannot read nope.json" "Traceback" -- "$CMD" ov.FCStd --sweep nope.json
echo '{bad' > bad.json
check "--render-list の壊れた JSON は 1 行"       1 "--render-list: bad.json is not valid JSON" "Traceback" -- "$CMD" ov.FCStd --render-list bad.json
# 図面のページの無い 3D モデルは図面を作って書く（寸法つき、--no-dimensions で無し）。描く物が無ければ 1 行
check "--export-drawings にページが無ければ図面を作る" 0 "a drawing made for the model" "Traceback" -- "$CMD" ov.FCStd --export-drawings d.pdf
"$CMD" -c 'import FreeCAD as App; App.newDocument("E").saveAs("empty.FCStd")' >/dev/null 2>&1
check "--export-drawings に描く物が無ければ 1 行"   1 "--export-drawings: nothing to draw" "Traceback" -- "$CMD" empty.FCStd --export-drawings d.pdf
out=$(timeout 120 "$CMD" ov.FCStd --render /proc/a.png 2>&1); code=$?
[ "$code" = 1 ] && [ "$(grep -c 'Cannot write' <<<"$out")" = 1 ] && ! grep -q "<class" <<<"$out" && ok "--render の書けない場所は 1 回だけ言う" || ng "--render の書けない場所は 1 回だけ言う" "code=$code $(tr '\n' '|' <<<"$out" | head -c 120)"
check "--render の親がファイルなら 1 行"          1 "--render: cannot write afile/a.png: Not a directory" "Traceback" -- "$CMD" ov.FCStd --render afile/a.png
check "--export-web の書けない場所は 1 行"        1 "--export-web: cannot write" "Traceback" -- "$CMD" ov.FCStd --export-web afile/a.html
check "--render は無いフォルダを作る（--export-web と同じ）" 0 "Wrote new/dir/a.png" - -- "$CMD" ov.FCStd --render new/dir/a.png
check "DWG に書くものが無ければ 1"               1 "nothing to write" "Traceback" -- "$CMD" sheet.FCStd -o empty.dwg
[ -e empty.dwg ] && ng "書くものが無い DWG は作らない" "empty.dwg がある" || ok "書くものが無い DWG は作らない"
check "3D の DWG は上から見た平面図と言う"        0 "seen from the top" "Converting:" -- "$CMD" ov.FCStd -o plan.dwg
# Jw_cad に書く（0.10.4、jww-tools の dxf2jww を同梱）: ファイルの頭が JwwData.、用紙と縮尺の指定が届く
check "-o x.jww で Jw_cad の図面を書く"           0 "dxf2jww:" "Traceback" -- "$CMD" ov.FCStd -o plan.jww --jww-paper A4 --jww-scale 1/2
[ "$(head -c 8 plan.jww 2>/dev/null)" = "JwwData." ] && ok "書いた .jww の頭が JwwData." || ng "書いた .jww の頭が JwwData." "$(head -c 8 plan.jww 2>/dev/null | od -c | head -1)"
check "書いた .jww を読み直せる"                   0 - "Traceback" -- "$CMD" plan.jww -o back.dxf
check "--help に終了コードの表"                   0 "10  --check-update" - -- "$CMD" --help
# 試用レポート（2026-12）の 3 回目（P1〜P9）: 旧記法の --sweep・--size・フォルダ・読めない一覧・検査の組み合わせ・上書き
check "--sweep z:0:360 は JSON のファイルが要ると言う" 1 "--sweep takes a motion JSON file" "No such file" -- "$CMD" ov.FCStd --sweep z:0:360
check "--size abc は受け付ける形を言う"            1 "--size: give the picture size in pixels as WxH or W" "invalid literal" -- "$CMD" ov.FCStd --render s.png --size abc
check "フォルダを渡すと「ディレクトリ」と言う"       1 "it is a directory" "not supported" -- "$CMD" "$T"
check "-o にフォルダを渡すと「ディレクトリ」と言う"  1 "Cannot export to $T: it is a directory" "not supported" -- "$CMD" ov.FCStd -o "$T"
check "--render-list の無いファイルは「読めない」"   1 "--render-list: cannot read nope.json" "cannot write" -- "$CMD" ov.FCStd --render-list nope.json
printf 'import FreeCAD as App\nd=App.newDocument("fl")\nd.addObject("Part::Box","A")\nb=d.addObject("Part::Box","B")\nb.Placement.Base=App.Vector(0,0,50)\nd.recompute()\nd.saveAs("fl.FCStd")\n' > fl.py
timeout 60 "$CMD" --no-check-on-save fl.py >/dev/null 2>&1
check "--design-check interference に浮きも出る"     0 '"rule": "floating"' - -- "$CMD" fl.FCStd --design-check interference
check "--design-check は名前をカンマで並べられる"     0 '"check": "interference"' - -- "$CMD" floor.FCStd --design-check all,interference
check "--design-check のカンマの中の知らない名前"    1 "no check named 'bogus'" "Traceback" -- "$CMD" floor.FCStd --design-check interference,bogus
"$CMD" ov.FCStd --render again.png --size 120x90 >/dev/null 2>&1
check "--render の上書きは Wrote の行で言う"         0 "Wrote again.png (replaced the file that was there)" - -- "$CMD" ov.FCStd --render again.png --size 120x90
LCFG=$(mktemp -d)
env XDG_CONFIG_HOME=$LCFG XDG_DATA_HOME=$LCFG LANG=C LC_ALL=C timeout 60 "$CMD" -c 'import FreeCAD as App; App.ParamGet("User parameter:BaseApp/Preferences/General").SetString("Language","Japanese")' >/dev/null 2>&1
check "設定の言語が日本語なら LANG=C でも日本語"   1 "部品どうしの干渉" - -- env XDG_CONFIG_HOME=$LCFG XDG_DATA_HOME=$LCFG LANG=C LC_ALL=C "$CMD" ov.FCStd --design-check
rm -rf "$LCFG"

if [ -n "$GUI" ]; then
  echo "== freecad (GUI, --hidden): $GUI"
  cat > render.py <<'PY'
import FreeCAD as App, FreeCADGui as Gui, Part
print("STDOUT-VISIBLE")
d = App.newDocument("r"); o = d.addObject("Part::Feature", "b"); o.Shape = Part.makeBox(10, 20, 30); d.recompute()
v = Gui.getDocument("r").activeView()
v.viewIsometric(); v.fitAll(); v.saveImage("iso.png", 300, 300, "White")
s = d.addObject("Part::Feature", "s"); s.Shape = Part.makeSphere(5, App.Vector(100, 0, 0)); d.recompute()
o.Visibility = False; v.fitAll(); v.saveImage("nc.png", 300, 300, "White")
print("SAVED")
PY
  check "--hidden: print が端末に出る"      0 "STDOUT-VISIBLE" "Segmentation" -- xvfb-run -a "$GUI" --hidden render.py
  check "--hidden: 例外で終了コード 1"      1 "boom" "Segmentation" -- xvfb-run -a "$GUI" --hidden fail.py
  out=$(timeout 120 xvfb-run -a "$GUI" --hidden fail.py 2>&1); n=$(grep -c RAN <<<"$out")
  [ "$n" = 1 ] && ok "--hidden: スクリプトは 1 回だけ" || ng "--hidden: スクリプトは 1 回だけ" "RAN が $n 回"
  # アニメーションの途中でなく iso で保存されたか: 箱の正面・右・上の 3 面が見える＝色が 3 種類以上
  python3 - <<'PY' && ok "--hidden: 視点切替を待たずに iso で保存される" || ng "--hidden: 視点切替を待たずに iso で保存される" "面の色が 3 種類未満"
from PIL import Image
im = Image.open("iso.png").convert("RGB"); cols = {c for n, c in im.getcolors(1 << 20) if n > 500 and c != (255, 255, 255)}
raise SystemExit(0 if len(cols) >= 3 else 1)
PY
  # 旧版の設定フォルダがあると設定移行のダイアログが出る。--hidden では出さずに走り切ること、GUI の設定を変えないこと
  OLDCFG=$(mktemp -d); mkdir -p "$OLDCFG/FreeCAD/v1-1" "$OLDCFG/data/FreeCAD/v1-1/Macro"
  printf '<?xml version="1.0" encoding="utf-8"?>\n<FCParameters><FCParamGroup Name="Root"><FCParamGroup Name="BaseApp"/></FCParamGroup></FCParameters>\n' > "$OLDCFG/FreeCAD/v1-1/user.cfg"
  cp "$OLDCFG/FreeCAD/v1-1/user.cfg" "$OLDCFG/before.cfg"
  out=$(XDG_CONFIG_HOME=$OLDCFG XDG_DATA_HOME=$OLDCFG/data timeout 60 xvfb-run -a "$GUI" --hidden render.py 2>&1); code=$?
  [ "$code" = 0 ] && ok "--hidden: 設定移行のダイアログで止まらない" || ng "--hidden: 設定移行のダイアログで止まらない" "終了コード $code（124 ならタイムアウト）"
  found=$(find "$OLDCFG/FreeCAD" -name user.cfg | head -1)
  if grep -q "MRU0\|MainWindowState" $(find "$OLDCFG/FreeCAD" -name user.cfg); then ng "--hidden: 最近使ったファイルやウィンドウ配置を書かない" "user.cfg に MRU0/MainWindowState"; else ok "--hidden: 最近使ったファイルやウィンドウ配置を書かない"; fi
  rm -rf "$OLDCFG"
  # 右上（ナビゲーションキューブの位置）が真っ白＝画面用の飾りが写り込んでいない
  python3 - <<'PY' && ok "--hidden: saveImage に NaviCube が写らない" || ng "--hidden: saveImage に NaviCube が写らない" "右上に白以外の画素"
from PIL import Image
im = Image.open("nc.png").convert("RGB"); w, h = im.size
px = [im.getpixel((x, y)) for x in range(int(w * 0.75), w) for y in range(0, int(h * 0.2))]
raise SystemExit(0 if sum(1 for p in px if p != (255, 255, 255)) < 20 else 1)
PY
fi
echo "== 合格 $pass / 不合格 $fail"
rm -rf "$T"
[ "$fail" = 0 ]
