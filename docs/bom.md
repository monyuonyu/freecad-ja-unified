# 部品表と購入の情報

## 何をするか

モデルの部品表（BOM）を CSV に書きます。部品ごとに 1 行で、数・品番・型番（MPN）・呼び・規格・
購入先・URL・単価・通貨・小計と、その行に足りない欄を出し、最後に通貨ごとの合計を足します。

- 部品は設計の検査が見る物と同じ（見えているボディ、ボディの外の形、リンク）。同じ元のリンク
  （部品の棚のねじ、何か所にも置いた部品）はまとめて 1 行、`FastenerQuantity` も数えます。
- 購入の情報は部品のプロパティに持ちます（グループ「Purchase」）: `PartNumber`（品番）・`MPN`（型番）・
  `Supplier`（購入先）・`URL`・`UnitPrice`（単価、数）・`Currency`（通貨、無ければ JPY）。
  部品、無ければリンクの元から読みます。別のファイルで二重に持ちません。
- 部品の棚の会社の部品は、棚の表（shelf.csv）の品番が `PartNumber` に入っています。
- 足りない欄は「品番か型番」「購入先」「URL」「単価」。行の「足りない欄」の列と、実行の最後の一覧に出ます
  （kicad-plus の `bom export` と同じ書き方）。
- 店のページは読みに行きません。単価は部品に書いた物を使います。
- 書くのは CSV（UTF-8、BOM 付きで Excel で開けます）か JSON。xlsx は書きません。

## 画面での使い方

部品表を出す画面の道具はありません（組立ワークベンチの「部品表」は別物で、列に `.Supplier` などの
プロパティを足せば購入の欄も出せます）。下のコマンドラインかスクリプトで使ってください。

## コマンドラインでの使い方

```
FreeCADCmd model.FCStd --bom 部品表.csv                          部品表と足りない欄
FreeCADCmd model.FCStd --bom 部品表.json                         JSON で
FreeCADCmd model.FCStd --bom-fields buy.json --bom 部品表.csv     ファイルの欄を入れてから部品表
FreeCADCmd model.FCStd --bom-fields 部品表.csv -o model.FCStd     書き込んだ部品表をファイルに残す
```

`--bom-fields` は部品の名前ごとの欄を入れます。名前は部品か元のラベル・名前、部品表の品名で、
`*` と `?` が使えます。当たる部品の無い名前は警告します。`-o` の前に入れるので、`-o x.FCStd` で
ファイルに残ります。

buy.json:

```json
{"Rail*": {"PartNumber": "HFS5-2020-300", "Supplier": "MISUMI", "URL": "https://example.com/hfs5",
           "UnitPrice": 520, "Currency": "JPY"},
 "Plate": {"MPN": "A5052P-5", "UnitPrice": "$12.5"}}
```

CSV なら、品名（name・部品）の列と、欄の列（品番 / PartNumber・型番 / MPN・購入先 / Supplier・URL・
単価 / UnitPrice・通貨 / Currency）。`--bom` で書いた CSV に書き込んだ物をそのまま読めます
（数量・小計などの列と合計の行は読み飛ばします）。単価は「¥1,200」「120円」「$0.35」「0.35 USD」も読めます。

出力の例:

```
部品表: 2 行（部品 4 個）
合計: 12.50 USD、1,560.00 JPY
  欄が無い（購入先）: 1 行: Plate
  欄が無い（URL）: 1 行: Plate
→ 部品表.csv
```

スクリプトから:

```python
import Bom
Bom.set_purchase(doc.getObject("RailLink"), part_number="HFS5-2020-300", supplier="MISUMI",
                 url="https://example.com/hfs5", unit_price=520, currency="JPY")   # リンクなら元に入る
Bom.set_purchase(plate, unit_price="$12.5")      # 通貨は書いた記号から
lines = Bom.rows(doc)                            # 行（dict）のリスト
print(Bom.totals(lines), Bom.missing(lines))
Bom.write_csv(doc, "部品表.csv")
Bom.merge_fields(doc, "buy.json")                # --bom-fields と同じ
```

`set_purchase` の None はそのまま、"" は消します。保存すれば次からも使われます。

## できないこと

- 店のページから値段・在庫を取ってくること（しません）。
- xlsx（書きません）。
- 部品の中の小さな部品（STEP の中の組立）を分けて数えること。読み込んだ形 1 つは 1 部品です。

[freecad-plus の使い方に戻る](help-index.md)
