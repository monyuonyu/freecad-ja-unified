# 更新とランチャー

## 何をするか

freecad-plus の新しい版が出ているかを GitHub に問い合わせ、取ってきて、ランチャーを切り替えます。
`gh` は要りません（GitHub の公開の API を直接読みます）。

- `--check-update`: 今動いている版、いちばん新しい版、この機体用のファイル名・アドレス・SHA256 を出します。
  新しい版があれば終了コード 10 です。
- `--update <フォルダ>`: この機体用のファイルをそのフォルダに取ってきて、公開されている SHA256 と照らします。
  Linux では続けて、ランチャーが新しい版を起動するように切り替えます。
- `--install-launchers [AppImage | squashfs-root]`: Linux のランチャーだけを作ります（取ってはきません）。
- `--no-launchers`: `--update` と一緒に付けると、取ってくるだけでランチャーは変えません。

### ランチャー（Linux）

`~/.local/bin` に 2 つのランチャー（短いシェルスクリプト）を置きます。

| ランチャー | 起動するもの |
|---|---|
| `freecad-plus` | 画面つきの FreeCAD |
| `freecadcmd-plus` | 画面なしの FreeCADCmd（AppImage に `freecadcmd` を付けて起動） |

どちらも `~/.local/share/freecad-plus/current` という **1 本のリンク**を起動します。リンクの先は AppImage、
または展開したフォルダの `squashfs-root/AppRun` です。更新で動かすのはこのリンク 1 本だけなので、
2 つのランチャーが違う版を起動することはありません（以前、`freecad-ja` が 0.9.8 を、`freecadcmd-ja` が
0.9.10 を起動していたという報告がありました）。

- **前の版のランチャー**: `~/.local/bin` にある、freecad-plus・freecad-ja・ja-unified の AppImage を起動する
  リンクや短いスクリプト（`freecad-ja`、`freecadcmd-ja` など）も、同じ作りのスクリプトに書き直し、
  同じリンクを起動させます。名前はそのまま使えます。
- 本家 FreeCAD の AppImage を起動するランチャー（`freecad` など）と、同じ名前でもほかのプログラムのファイルには触りません。
- FUSE が無い所（WSL・コンテナ）では、AppImage を `~/.local/share/freecad-plus/versions/<版>/squashfs-root` に
  展開して、その `AppRun` をリンクの先にします。
- `~/.local/bin` が PATH に入っていなければ、そう 1 行で知らせます。

## 画面での使い方

画面から更新を確かめる・取ってくる機能はありません（起動したときの確認もしません）。

今の版を見るには、☰ メニュー → ヘルプ →「**この版について（freecad-plus）**」を開きます。
freecad-plus の版、元にした FreeCAD の版とコミット、freecad-plus のページへのリンクが出ます。
新しい版はそのページ（リリースの一覧）で確かめるか、下のコマンドを使ってください。

## コマンドラインでの使い方

```
# 新しい版があるか（取ってはこない）
FreeCADCmd --check-update

# 取ってきて確かめ、ランチャーを切り替える（Linux）
FreeCADCmd --update ~/opt/freecad-plus

# 取ってくるだけ（ランチャーは今のまま）
FreeCADCmd --update ~/opt/freecad-plus --no-launchers

# 手元の AppImage（または展開したフォルダ）をランチャーが起動する版にする
FreeCADCmd --install-launchers ~/opt/freecad-plus/FreeCAD_..._v0.10.0-Linux-x86_64.AppImage
FreeCADCmd --install-launchers ~/opt/freecad-plus/squashfs-root
```

AppImage から起動しているときは、`--install-launchers` の後ろを省けます（動いている AppImage を使います）。

```
./FreeCAD_..._v0.10.0-Linux-x86_64.AppImage freecadcmd --install-launchers
```

一度ランチャーを入れたあとは、`FreeCADCmd` の代わりに `freecadcmd-plus` と打てます。

```
freecadcmd-plus --check-update
freecadcmd-plus --update ~/opt/freecad-plus
```

## 結果の読み方

`--check-update` の出力（標準出力）:

```
running: v0.9.20
latest:  v0.10.0 https://github.com/monyuonyu/freecad-plus/releases/tag/v0.10.0
file:    FreeCAD_26.3.0dev-b48098e_v0.10.0-Linux-x86_64.AppImage
address: https://github.com/monyuonyu/freecad-plus/releases/download/v0.10.0/...
sha256:  4d02f7aa...
launcher: /home/you/.local/bin/freecad-plus -> /home/you/opt/.../...v0.9.20-Linux-x86_64.AppImage (0.9.20)
launcher: /home/you/.local/bin/freecadcmd-plus -> ... (0.9.20)
```

- `running`: 今の版。自分でビルドしたものは `dev` で、そのときは `(a build of one's own: not compared)` と出て比べません。
- 新しい版が無ければ `up to date` の行が出ます。新しい版があるときは、その行が無く、終了コードが 10 になります。
- `launcher:` の行は Linux だけで、ランチャーごとに起動するファイルと版です。版がそろっていないと
  `the launchers start different versions (...)` と出ます。`--install-launchers` か `--update` で 1 つにそろいます。

`--update` の出力:

```
downloaded and checked: /home/you/opt/freecad-plus/FreeCAD_..._v0.10.0-Linux-x86_64.AppImage
launchers: /home/you/.local/share/freecad-plus/current starts /home/you/opt/.../...AppImage (0.10.0)
  /home/you/.local/bin/freecad-ja (was /home/you/old/...ja-unified-0.9.8-Linux-x86_64.AppImage)
  /home/you/.local/bin/freecad-plus (new)
  /home/you/.local/bin/freecadcmd-plus (already)
```

- 進み具合は標準エラーに `update: 10%` のように 10 % ごとに出ます。
- `(new)` は新しく作った、`(was ...)` は前に起動していたものから書き直した、`(already)` は同じ内容で変えていない、です。
- もう新しい版を使っていれば `nothing to download` と出て、何も取ってきません。

終了コード:

| コード | 意味 |
|---|---|
| 0 | 新しい版は無い（`--check-update`）、または取ってきて確かめた（`--update`） |
| 10 | `--check-update`: 新しい版が出ている |
| 1 | エラー（GitHub に問い合わせられない、SHA256 が合わない、ファイルが無い など。理由は標準エラーに 1 行） |

## できないこと・注意

- **ネットにつながっていないと**、`update: could not ask GitHub (...)` と出て終了コード 1 です。
- 公開されている SHA256 が無い版は取ってきません。SHA256 が合わなかったファイルは消してから止まります。
- **Windows**: 取ってくるのはインストーラ（`...-Windows-x86_64-installer.exe`）で、取ってきて確かめるところまでです。
  インストーラは自分で実行してください（ショートカットはインストーラが作ります）。
  `--install-launchers` は Linux だけで、Windows では `Linux only` と出て終了コード 1 です。
- **macOS**: この機体用のファイルが公開されていません。`--check-update` は版を比べるだけで、`--update` はエラーになります。
- `--check-update` と `--update` は、ほかのファイルやオプションより先に、それだけで動きます。
- `--update` は、`--check-update` で新しい版があっても終了コード 10 にはせず、取ってきたら 0 です。
- 本家 FreeCAD の AppImage と、そのランチャーには触りません。
- 古い版の AppImage そのものは消しません。要らなければ自分で消してください。

[freecad-plus の使い方（目次）](help-index.md)
