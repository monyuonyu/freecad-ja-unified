# Issue 29862: in a spreadsheet with aliases a, b, c, d (an empty row above d), deleting the row of the
# unused alias c and undoing it leaves alias d broken. Do removeRows + undo in a transaction and check
# that every alias still resolves to its cell and that the expressions using it still recompute.
import FreeCAD, os
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "29862", "test.FCStd"))
doc.UndoMode = 1
sh = [o for o in doc.Objects if o.TypeId == "Spreadsheet::Sheet"][0]
def aliases():
    out = {}
    for c in sh.getUsedCells():
        a = sh.getAlias(c)
        if a:
            out[a] = c
    return out
before = aliases()
print("before:", before)
for a, c in sorted(before.items()):
    print(" ", a, c, sh.getContents(c), "getCellFromAlias:", sh.getCellFromAlias(a))
# the file names the unused alias "df" (the issue text says "c")
key = "c" if "c" in before else "df"
row_c = before[key].lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
doc.openTransaction("del")
sh.removeRows(row_c, 1)
doc.commitTransaction()
doc.recompute()
print("after delete:", aliases())
doc.undo()
doc.recompute()
after = aliases()
print("after undo:", after)
bad = []
for a, c in sorted(before.items()):
    cf = sh.getCellFromAlias(a)
    try:
        v = getattr(sh, a)
    except Exception as e:
        v = "ERR %s" % e
    print(" ", a, "cell", c, "getCellFromAlias", cf, "value", v)
    if cf != c or (isinstance(v, str) and v.startswith("ERR")):
        bad.append(a)
errs = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in str(o.State)]
print("objects in error:", errs)
print("REPRODUCED (broken aliases %s)" % bad if bad or errs else "NOT_REPRODUCED")
