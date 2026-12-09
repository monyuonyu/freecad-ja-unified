# Issue 27252: PolarPattern of a pad with negative taper fails/shows wrong result for some
# occurrence counts (6, 3, 13...). Compare pattern volume with base and with n copies.
import os
import FreeCAD as App, Part
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/27252/Polar.FCStd")
pp, pad = doc.PolarPattern, doc.Pad
print("OCC", Part.OCC_VERSION, "mode", getattr(pp, "TransformMode", None), "originals", [o.Name for o in pp.Originals])
for o in doc.Objects: o.touch()
doc.recompute()
base = pad.Shape.Volume
res = {}
for n in (2, 3, 4, 5, 6, 7, 8, 12, 13):
    pp.Occurrences = n
    doc.recompute()
    v = pp.Shape.Volume if not pp.Shape.isNull() else 0
    res[n] = (pp.State, round(v / base, 3), pp.Shape.isValid() if not pp.Shape.isNull() else None)
    print(n, res[n])
bad = [n for n, (st, r, val) in res.items() if "Invalid" in st or not val or r < 1.0 + 1e-6 and n > 1]
if bad:
    print("REPRODUCED: failing/odd results for occurrences", bad)
else:
    print("NOT_REPRODUCED: every count gave a valid, larger shape")
