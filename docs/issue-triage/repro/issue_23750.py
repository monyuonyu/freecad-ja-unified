# Issue 23750: LinearPattern corrupts the body (invalid solid, wrong volume).
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/23750/linearpattern_corrupt.FCStd.FCStd")
doc.recompute()
lp = doc.LinearPattern
print("Originals:", [o.Name for o in lp.Originals], "Occurrences:", lp.Occurrences, "Length:", lp.Length, "Mode:", getattr(lp, "Mode", None))
base = lp.BaseFeature.Shape
s = lp.Shape
print("base (%s): valid=%s vol=%.4f faces=%d" % (lp.BaseFeature.Name, base.isValid(), base.Volume, len(s.Faces)))
print("pattern: state=%s valid=%s vol=%.4f faces=%d solids=%d" % (lp.State, s.isValid(), s.Volume, len(s.Faces), len(s.Solids)))
try:
    s.check(True); print("check: ok")
except Exception as e:
    print("check:", str(e).strip().replace("\n", " | ")[:300])
if not s.isValid() or s.Volume < base.Volume - 1e-3:
    print("REPRODUCED: pattern result is invalid / smaller than its base")
else:
    print("NOT_REPRODUCED")
