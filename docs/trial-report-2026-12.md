# 試用レポート（2026-12、Muse）への対応

0.9.11 を試してもらったときの指摘と、それぞれにどうしたか。F1〜F7 は 2026-12-05 の最初のレポート（0.9.11 で対応）、
N1〜N23 は 0.9.11 を試した 2 回目のレポート（0.9.12 で対応）、O1・O2 と P1〜P9 は 0.9.13〜0.9.15 を試した 3 回目のレポート
（0.9.17 で対応）、G1〜G3・G14〜G16 は 4 回目のレポートの GUI の指摘のうちこちらで受け持った分（0.9.18 で対応）。どの指摘も、直す前にこちらで再現を確かめた。

コミットは FreeCAD 本体（`unified-ui` ブランチ）のもの。試験は `tests/run.sh`（CLI）と `FreeCADCmd -t TestDesignCheck`。

## 4 回目（GUI: G1〜G3、G14〜G16、0.9.18）

GUI の試験は `FreeCAD -t TestEditionGui`（xvfb、LANG=C と ja_JP の両方）。

| # | 内容（短く） | 対応 | 理由・どう直したか | コミット |
|---|---|---|---|---|
| G1 | ウィンドウの題名が「FreeCAD 26.3.0dev」で、freecad-plus だと分からない | 直した | 統合環境の設定（`configureIntegratedEnvironment`）で名前を freecad-plus とし、版は release.txt（リリースのビルドが書く）から読む。題名は「[*] 部品1 - freecad-plus 0.9.18 (FreeCAD 26.3.0dev)」: タグの `ja-unified-` を外した版、もとの FreeCAD の版は括弧に残し、文書の名前は本家どおり前に。自分でビルドしたものは「dev」。実行ファイルの名前は変えない（設定の場所・本家のスクリプトが使うため） | 4087d132f |
| G2 | 文字の道具が「文字（試験中） (実験的)」と注記が 2 つ | 直した | 「(実験的)」は本家の Command.cpp が試験中のコマンドの名前の後ろに足すもので、用語表の名前「文字（試験中）」にも注記がある。名前に注記がもう入っていれば足さないようにし、括弧も訳せるように（日本語は「（試験中）」）。訳語は用語表に合わせて「実験的」→「試験中」（説明の先頭も）。ほかに注記の付くコマンドは開発中の先行版の「形ごと固定（グループ）」だけで、既定では出ない（出したときは「（開発中の先行版）」が 1 つ） | dec73c418 |
| G3 | 初めて起動したときの「ようこそ」が本家のまま（言語・単位・見た目）で、何が違うのか分からない | 直した（短く） | 新しい手順の画面は作らず、本家の箱の見出しを「freecad-plus へようこそ」にし、その下に 4 行だけ: 画面は 1 つ（ワークベンチの切り替えなし）、Ctrl+K で道具を探す、右下の設計の検査、右上の AI。下の選択肢は本家のまま動く | 84d4f5113（訳の置き場所の誤りを 7ed7d6e47 で直した） |
| G14 | 「この版について」がブラウザでリポジトリを開くだけで、版が分からない | 直した | 先に小さな画面を出す: freecad-plus の版、もとにした FreeCAD の版とコミット、リポジトリへのリンク、「FreeCAD の公式の版ではなく、FreeCAD プロジェクトとは関係がない。不具合は freecad-plus へ」。「ページを開く」で前と同じページを開く。リリースではパッチを当てたあとのコミットはビルドの機械にしか無いので、もとの FreeCAD のコミットをリリースのビルドが base.txt に書く（release.yml）。自分でビルドしたものは、そのビルドのコミットを「このビルドのコミット」として出す | 866338b70、release.yml |
| G15 | GL の無い環境（offscreen の Qt）で設定の画面が開かないのでは | 再現しなかった（変更なし） | xvfb・`QT_QPA_PLATFORM=offscreen`・GLX を外した xvfb（`-extension GLX`）の 3 通りで、設定の画面を開いて 57 ページを全部表示した。どれも開き、落ちない（offscreen では「QOpenGLWidget is not supported」と 2 回出るだけ）。3D ビューのページ（アンチエイリアスの選択肢）も GL の文脈を作らずに出る。試験に入れて、これからも見張る | af83009d3・ed5aab85d（試験） |
| G16 | 壊れたファイルを GUI で開くと「basic_ios::clear: iostream error」がそのまま出る | 直した | CLI の 1 行の判定（空・zip でない）を `App::whyNotADocument()` にまとめ、CLI・`FreeCAD.openDocument()`・GUI の「開く」で同じ言葉に。GUI はメッセージボックス（「…を開けません。ファイルが空です」など日本語）とレポートビューに 1 行。途中で切れたファイル（zip の頭はある）は「ファイルが途中で切れているか、壊れています」。切れたファイルは前もって断らない（後ろだけ切れたものは今も一部読めるため）。画面が隠れている（`--hidden` のスクリプト）ときはメッセージボックスを出さない。空・でたらめ・半分で切った FCStd で試験し、文書が開きかけで残らないことも確かめる | 7ed7d6e47 |

## 3 回目（O1・O2、P1〜P9、0.9.17）

| # | 内容（短く） | 対応 | 理由・どう直したか | コミット |
|---|---|---|---|---|
| O1 | `--export-web /nonexistent/dir/a.html` は成功し、同じ場所への `--render` は失敗する。run.sh の検査が AppImage で落ち続ける | 直した（作る方に揃えた） | 無いフォルダを作るのはスクリプトに便利なので、作る方に揃えた: `--render`（`--render-list` の各絵も）・`--export-svg`・`--export-polygons`・`--export-pptx`・`--interference-report`・`--design-check-out`・`-o` も、`--export-web`・`--export-drawings`・`--export-plates`・`--export-mjcf` と同じく無いフォルダを作る。`-o` は書けなかったら作ったフォルダを消す。親がファイルなら「Not a directory」の 1 行（前は「File exists」）。こちらのソースのビルドで run.sh が通ったのは、ふつうの利用者では `/nonexistent` を作れず（Permission denied）`--export-web` も失敗していたため。評価の VM は root で動いていたらしく（レポートの K3 で tar が所有者を変えようとしたのは root で動くときだけ）、`/nonexistent` を作れて成功になった。run.sh の書けない場所は、root でも書けない `/proc/a.png` と「親がファイルのパス」に変えた | db46b78f7 |
| O2 | DXF・DWG の書き出しで「ImpExpDxf - unknown curve type: 8」が 17〜40 回 | 直した | 8 は OpenCASCADE の GeomAbs_OtherCurve（3D の曲線を持たない辺）。正体は、球の極やフィレットの角にできる「つぶれた辺」（長さ 0 の点）で、描くものが無い。つぶれた辺は飛ばし、面の上にだけある曲線・双曲線・放物線・オフセット曲線は、楕円やスプラインを分割するときと同じ短い線（ポリライン）で書く。それでも書けない辺は、形ごとに数を 1 行で言う | 288014e03 |
| P1 | `--sweep z:0:360` が「cannot read z:0:360: No such file」とだけ言う | 直した | ファイルが無く「軸:始め:終わり」の形なら、「--sweep は動きの JSON ファイルを取る」と例（`{"moving": ["Arm"], "axis": [...], ...}`）と `--help` の案内を 1 行で。なお、こちらの履歴では `--sweep` は最初から JSON ファイルで、`z:0:360` の書き方の版は無かった（だから「旧記法」とは言わず「ファイルではない」と言う） | 2391ad5d8 |
| P2 | `--render --size abc` で Python の「invalid literal for int()」 | 直した | 描く前に確かめ、「--size: give the picture size in pixels as WxH or W (e.g. 1600x1200, or 800 for 800x600), not 'abc'」と `--section` のように受け付ける形を言う。0 以下・数が 3 つも同じ | a52a58b01 |
| P3 | `--design-check interference` の JSON に浮き（floating）が無い。一覧では interference の規則に入っている | 直した（出す方に） | 浮きは interference の検査の中で計算しているので、一覧を直すのでなく、interference 単独でも `all` と同じく計算して出す方にした。重なり以外（浮き・ねじの 2 つ）を `all` と同じ形の `issues` に、`checks`・`not_checked` も付ける。終了コードも `all` と同じ: エラーで 1、警告は `--strict` で 1、情報（浮き）は 0。浮きを調べる分、interference 単独は少し重くなる | 83a0f6b5f |
| P4 | フォルダを入力や `-o` に渡すと「File format not supported: /tmp 」（末尾に空白） | 直した | 「Could not open /tmp: it is a directory (give a model file in it)」「Cannot export to /tmp: it is a directory (give a file name, e.g. -o /tmp/model.step)」、終了コード 1。「File format not supported」の末尾の空白も消した | d414dfb19 |
| P5 | 現場の DWG で「Converting: ['…/dxf2dwg', '/tmp/tmp…', …]」が通常の出力に出る | 直した | 変換のコマンドと、dxf2dwg 自身の「Reading DXF file /tmp/tmp…」「Writing DWG file …」はログ（`--write-log`・`--log-file`）だけに。変換が失敗したときは、エラーにコマンドと dxf2dwg の最後の行を付ける。`-v` のような詳しく出すスイッチは FreeCADCmd に無いので、ログを使う。DWG を読むときの「Converting:」「Conversion successful」も同じ | 0f8957aef |
| P6 | ラベル「設備A」のグループが 2 つあると、片方の画層が「設備A001」 | 直した（判断の前提だけ違った） | 「設備A001」は内部名ではなく、FreeCAD が同じラベルの 2 つめに付けた番号（設定 DuplicateLabels が切りなら、ラベルを付けた時点で 設備A001 に変わる。内部名は別の G2 など）。画層はもともとラベルから作っていて、内部名は使っていない。利用者は両方を「設備A」と名付けたので、グループ・Draft の画層のラベルが「ほかのラベル＋数字 3 桁」（FreeCAD が付ける番号）なら、そのラベルの画層に入れ、知らせに「設備A001 -> 設備A」と書く。「棚2024」のような自分で付けた番号はそのまま。残る曖昧さ: 自分で「設備A」と「設備A001」を別物として名付けた場合も 1 つの画層になる | 4b3f01738 |
| P7 | `--render-list` の無いファイルで「cannot write」 | 直した | 一覧の読み込みを別にして「--render-list: cannot read nope.json: …」 | ea864a2ea |
| P8 | `--design-check` が検査の名前を 1 つしか受け付けない | 直した | `interference,sweep` のようにカンマで並べられる。名前ごとに今までと同じ 1 行で確かめ（「no check named 'bogus' (the checks: all, interference, sweep; several: interference,sweep)」）、順に 1 回ずつ走らせる。JSON は各検査の欄を並べ、`checks` に走らせたもの（sweep も）。どれかが失敗なら終了コード 1。`all` は interference を含むので、並べても 2 回は走らせない | 50dd9c85c |
| P9 | `--render` が既存のファイルを黙って上書きする | 直した（言うだけ） | CLI の道具の常どおり上書きは続け、聞き返しはしない（スクリプトが止まる）。「Wrote a.png (replaced the file that was there)」と言う。`--render-list` の各絵・`--export-svg`・`--export-polygons`・`--export-pptx`・`--export-web` も同じ | 8ff3475c2 |

## 2 回目（N1〜N23、0.9.12）

| # | 内容（短く） | 対応 | 理由・どう直したか | コミット |
|---|---|---|---|---|
| N1 | 途中で切れた FCStd で部品の形が読めない（Failed to load BRep file）のに、検査は 0/0/0・終了コード 0 | 直した | 形の無い部品は「重なりなし・浮きなし」に数えられていた。文書を開いた後、形が空の物を FCStd の中身と突き合わせ、中身があるのに読めていない（切れている・欠けている）物を**エラー**「ファイルから読めなかった形」に（6 件以上は 1 件にまとめる）。zip の目次まで切れたファイルは、各ファイルの頭を順に読んで調べる。`--design-check interference` では `not_loaded` に出して終了コード 1。空のまま保存した形はエラーにしない | 859f11913, b21f010e3 |
| N2 | でたらめな中身・半分壊れたファイルで、トレースバックと「no document is open」 | 直した | `.FCStd` が zip でなければ開く前に「Could not open x.FCStd: not a FreeCAD document（…）」、空なら「the file is empty」、開いている途中で壊れていれば「the file is damaged or cut short」。開けなかったモデル（読み込むファイルも）は、無いファイル（F4）と同じくそこで止まり終了コード 1。スクリプトの失敗は今までどおり先へ進む | f17738c81 |
| N3 | 設定の言語が日本語なのに、画面なしの検査の題・文が英語のまま | 一部 | **再現しなかった**: LANG=C・LC_ALL=C で設定に Language=Japanese を保存すると、ソースのビルドでも 0.9.11 の AppImage でも日本語になる（設定を先に見て、無いときだけ環境変数を見る作り）。別の設定フォルダ（AppImage の `--appimage-portable-config`、コンテナの HOME など）に保存されていた可能性がある。設定が無いときの環境変数は LANG だけを見ていたので、gettext と同じ LC_ALL → LC_MESSAGES → LANG の順に直した。設定に従うことを run.sh で確かめるようにした | 859f11913 |
| N4 | FCStd を何個も渡すと最後の 1 個だけ検査、ほかは黙って無視 | 直した（止める方に） | 1 個ずつ検査して JSON を並べる案もあったが、止める方にした: JSON の形がファイルの数で変わらない、`--ignore-pairs`・`--sweep` はモデルごとのもの、大きなモデルを全部 1 つのプロセスに開かずに済む、シェルのループ 1 行で足りる。何も開かずに「One model at a time: 2 files were given (…)」と言って終了コード 1。同じく最後の 1 個だけを書いていた `--render`・`--export-*`・`-o` も止める | f17738c81 |
| N5 | `--design-check bogus` で何も調べず全部 0・終了コード 0 | 直した | 実際は、知らない名前でも黙って全部の検査を走らせていた。all・interference・sweep 以外は「no check named 'bogus' (the checks: all, interference, sweep)」で終了コード 1 | b21f010e3 |
| N6 | 部品が 1 つの文書では浮きを調べない | 直した（言うようにした） | 部品が 1 つなら接する相手が無く、浮きは意味が無いので調べないのは今までどおり。黙っていたのをやめ、JSON の `not_checked` に `{"rule": "floating", "why": "立体の部品が 2 つ未満: 接する相手が無い"}` | 859f11913 |
| N7 | z=0 に置いた部品が「浮き」になる（ほかの部品に接していないと浮き） | 直した | モデルのいちばん低い所（全部の立体の Z の最小）を床とし、床に載っている部品は浮きにしない。z=0 決め打ちでなく最小の Z にしたのは、床の高さが 0 でないモデル（STEP など）でも同じに働くため。指摘は減る方だけ（うるさくしない）。床より上で何にも接していない部品は今までどおり「浮いていないか」。文を「どの部品にも床（モデルのいちばん低い所）にも接していない」に | 859f11913 |
| N8 | DWG に書けるものが何も無いのに終了コード 0 と空の DWG | 直した | 平面図に図形が 1 つも無ければ（表だけの文書・全部隠した部品）、変換の前に理由つきで止め、ファイルを作らずに終了コード 1（「DWG: nothing to write (the 1 objects are hidden); o.dwg was not written」）。GUI の書き出しでもエラーになる | bc99a06c5 |
| N9 | `--ignore-pairs` のファイルが無いとトレースバック | 直した | 「--ignore-pairs: cannot read nope.txt: …」の 1 行と終了コード 1。`--sweep` のファイルが無い・JSON が壊れているときも同じ | b21f010e3, f17738c81 |
| N10 | `--render-list` の JSON が壊れているとトレースバック | 直した | 「--render-list: bad.json is not valid JSON: …（行・桁）」の 1 行 | f17738c81 |
| N11 | 図面の無いファイルに `--export-drawings` でトレースバック | 直した | 「--export-drawings: No drawing page in …」の 1 行 | f17738c81 |
| N12 | `--render`・`--export-web` の失敗で `<class 'OSError'>:` と同じ文が 2 回 | 直した | 画面なしの検査・書き出し（DesignCheck・PartViews・PlateCut・MjcfExport）を共通の入口から呼び、利用者が起こしうる誤り（OSError・ValueError・RuntimeError）はオプション名つきの 1 行に（「--render: Cannot write file: …」「--export-web: cannot write /nonexistent: …」）。プログラムの誤り（TypeError など）はトレースバックを残す。`-o` の書き出しの誤りも「Export failed」の行で 1 回だけ言う | f17738c81 |
| N13 | 知らないオプションでオプションの一覧が何ページも出る | 直した | 「unknown option --design-chek (did you mean --design-check?)」と「See 'FreeCADCmd --help' for the options.」の 2 行、終了コード 1。候補は 2 文字（長い名前は 3 文字）違いまで | f17738c81 |
| N14 | 値の無い `--sweep` でヘルプが全部出る | 直した | 「the required argument for option '--sweep' is missing」と `--help` の案内だけ（N13 と同じ所） | f17738c81 |
| N15 | JSON をファイルに書く方法が無い（標準出力だけ） | 直した | `--design-check-out report.json`。標準出力には「Wrote report.json (0 errors, 1 warnings, 0 notes)」の 1 行。書けなければ 1 行で終了コード 1 | b21f010e3, f17738c81 |
| N16 | 警告で失敗にする `--strict` が無い | 直した | `--strict` で警告でも終了コード 1（interference は測れなかった組でも）。付けなければ今までどおり | b21f010e3, f17738c81 |
| N17 | 規則ごとの時間が分からない | 直した | JSON の `checks` に、検査ごとの `{"check", "rules", "seconds"}`。時間は検査（関数）ごと: 干渉・ねじ・浮きは 1 回の計算で同時に出るので、規則ごとには分けられない | 859f11913, b21f010e3 |
| N18 | 検査の名前の誤りを、`--render` の視点名のように言ってほしい | 直した | N5 と同じ | b21f010e3 |
| N19 | 3D のモデルを `-o model.dwg` にすると黙って平面図になる | 一部（言うようにした） | 動きは変えない（DWG の書き出しは現場の平面図のための作りで、3D は STEP が向く）。DWG の知らせの 1 行目を「DWG plan (2D, seen from the top; for the 3D model write .step)」に。`--help` の例と README にも書いた | bc99a06c5, f17738c81 |
| N20 | FUSE の無い環境（コンテナ・WSL）で AppImage が生の FUSE のエラーで起動しない | 直した（README） | AppImage の実行部はそのまま。README に `--appimage-extract-and-run`・`APPIMAGE_EXTRACT_AND_RUN=1`（毎回展開するので起動に約 1 分。0.9.11 で確かめた）と、一度 `--appimage-extract` して `squashfs-root/AppRun freecadcmd …` で起動する方法を書いた | README |
| N21 | コマンドごとに終了コードがばらばら | 直した | 不具合だったのは DWG の「書くものが無いのに 0」（N8）。ほかは 0 成功・1 失敗・sys.exit の値・`--check-update` の 10（新しい版がある）で揃っていた。表を `--help` と README に | f17738c81, bc99a06c5 |
| N22 | `--design-check screws` でねじ穴が無いと何も言わない | 一部 | `screws` という検査は無く、全部の検査が黙って走っていた（N5 と同じ原因）。今は「no check named 'screws'…; thread_fit (Screws in threaded holes) is checked by 'all'」で終了コード 1。「ねじ穴が無いので調べることが無い」の情報は足さない: ねじの無いモデルすべてに指摘が 1 件増える（うるさくなる）。何を調べたかは `checks` の thread_fit で分かる | b21f010e3 |
| N23 | JSON にどの規則を調べたかが無い | 直した | `checks` の `rules`（調べた規則の名前）と、`not_checked`（調べなかった規則と理由。部品が 1 つのときの浮きなど）。全部の規則がどれかの検査に 1 回ずつ入っていることを試験で確かめる | 859f11913, b21f010e3 |

## 最初のレポート（F1〜F7、0.9.11）

| # | 内容（短く） | 対応 | 理由・どう直したか | コミット |
|---|---|---|---|---|
| F1 | 英語（C/POSIX）の設定で JSON の「mm³」が「?」になる | 直した | 標準出力を UTF-8 に | faf4328cf |
| F2 | 「どこにも接していない」が 59 件並んで、1 件の重なりが埋もれる | 直した | 同じ規則の情報が 6 件以上なら、JSON では件数つきの 1 件に | faf4328cf |
| F3 | `--export-svg x.dxf` で SVG を x.dxf の名前で書いて「書いた」と言う | 直した | 拡張子が違えば、何もせずに止める | faf4328cf |
| F4 | 無いファイルを渡すと、トレースバックと「no document is open」 | 直した | 「No such file」とだけ言って止まる | faf4328cf |
| F5 | コマンドラインの表示が英語（`--help`、検査の title/message/fix、拘束の矛盾） | 一部 | 検査の結果はアプリの言語の設定（無ければロケール）に従い、日本語の設定なら日本語で出る。英語に見えたのは評価の VM が英語の設定で、F1 の文字化けも重なったため。`--help` の日本語化は見送り（オプションの説明は本家の文面が大半で、訳すと本家との差分が膨らむ）。続きは N3 | — |
| F6 | スケッチの拘束の矛盾の知らせの文言（保存時に 2 回出ていた） | 直した | 「…: 2, 3」と 1 行に、保存時の検査で 2 回出さない | faf4328cf |
| F7 | 残っている不具合の説明 | README | 土台の OpenCASCADE の不具合（B スプラインの押し出しの体積など）を README の「まだ残っているもの」に | README（7a42eeff） |
