# Issue 31784: a literal range reference into another sheet (Bind, or sum(Source.cells[<<B3:B5>>]))
# is not adjusted when rows are inserted in the source sheet, so it silently reads the wrong cells.
# Checks Target's Bind of Source.B3:B5, plus a single-cell reference =Source.B3 (which is adjusted) as control.
import FreeCAD
doc = FreeCAD.newDocument("r31784")
src = doc.addObject("Spreadsheet::Sheet", "Source")
tgt = doc.addObject("Spreadsheet::Sheet", "Target")
for r, v in ((3, 10), (4, 20), (5, 30)):
    src.set("B%d" % r, str(v))
tgt.setExpression(".cells.Bind.C1.C3", "tuple(Source.cells, <<B3>>, <<B5>>)")
tgt.set("E1", "=Source.B3")
doc.recompute()
def g(c):
    try:
        return tgt.get(c)
    except Exception as e:
        return "ERR"
before = [g("C1"), g("C2"), g("C3"), g("E1")]
src.insertRows("1", 1)
doc.recompute()
after = [g("C1"), g("C2"), g("C3"), g("E1")]
print("before", before)
print("after ", after)
print("bind expr", [e for e in tgt.ExpressionEngine])
print("E1", tgt.getContents("E1"))
bad = [float(x) if x != "ERR" else None for x in after[:3]] != [10.0, 20.0, 30.0]
print(("REPRODUCED" if bad else "NOT_REPRODUCED") + " after insertRows: C1..C3=%r (want 10,20,30) single=%r" % (after[:3], after[3]))
