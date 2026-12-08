# Issue 9963: inch quantities are shown as "in" for zero but as '"' for non-zero values
import FreeCAD
U = FreeCAD.Units
res = {}
for i, name in enumerate(U.listSchemas()):
    U.setSchema(i)
    a = U.Quantity(0, U.Length).UserString
    b = U.Quantity(25.4, U.Length).UserString
    print(i, name, repr(a), repr(b))
    res[name] = (a, b)
bad = []
for name, (a, b) in res.items():
    ua = a.split(" ", 1)[-1] if " " in a else a.lstrip("0123456789.,-")
    ub = b.split(" ", 1)[-1] if " " in b else b.lstrip("0123456789.,-")
    if ua.strip() != ub.strip():
        bad.append((name, a, b))
U.setSchema(0)
print("REPRODUCED %r" % bad if bad else "NOT_REPRODUCED")
