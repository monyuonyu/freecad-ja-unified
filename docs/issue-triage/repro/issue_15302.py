# Issue 15302: expressions _math.pi and _math.e fail (pi/e are lexed as constants after '.'), while _math.tau works
import FreeCAD, math
doc = FreeCAD.newDocument("t15302")
s = doc.addObject("Spreadsheet::Sheet", "S")
cases = {"A1": ("=_math.tau", math.tau), "A2": ("=_math.pi", math.pi), "A3": ("=_math.e", math.e)}
bad = []
for cell, (expr, want) in cases.items():
    try:
        s.set(cell, expr)
        doc.recompute()
        v = s.get(cell)
        print(cell, expr, "->", v)
        if abs(float(v) - want) > 1e-12:
            bad.append(expr)
    except Exception as e:
        print(cell, expr, "-> error", repr(e))
        bad.append(expr)
# also via setExpression on a property
b = doc.addObject("App::FeaturePython", "P")
b.addProperty("App::PropertyFloat", "V")
for expr in ("_math.pi", "_math.e"):
    try:
        b.setExpression("V", expr)
        doc.recompute()
        print("setExpression", expr, "->", b.V)
    except Exception as e:
        print("setExpression", expr, "-> error", repr(e))
        if expr not in bad:
            bad.append(expr)
print(("REPRODUCED (" + ", ".join(bad) + " fail)") if bad else "NOT_REPRODUCED")
