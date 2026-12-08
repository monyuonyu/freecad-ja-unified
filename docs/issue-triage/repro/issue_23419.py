# Issue 23419: integral values > INT_MAX in expressions come out as -2147483648.
import FreeCAD as App
doc = App.newDocument("t")
vs = doc.addObject("App::VarSet", "VarSet")
sh = doc.addObject("Spreadsheet::Sheet", "Sheet")
cases = (("2147483647", 2147483647.0), ("2147483648", 2147483648.0),
         ("12345678901", 12345678901.0), ("12345678901.0", 12345678901.0),
         ("12345678901.1", 12345678901.1))
bad = []
for i, (lit, want) in enumerate(cases):
    ev = vs.evalExpression(lit)
    sh.set("A%d" % (i + 1), "=" + lit)
    doc.recompute()
    cell = sh.get("A%d" % (i + 1))
    print("%-15s evalExpression=%r  sheet=%r" % (lit, ev, cell))
    if abs(float(ev) - want) > 1 or abs(float(cell) - want) > 1:
        bad.append(lit)
if bad:
    print("REPRODUCED: wrong values for", bad)
else:
    print("NOT_REPRODUCED: all literals evaluated correctly")
