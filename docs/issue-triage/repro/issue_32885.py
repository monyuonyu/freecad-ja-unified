# Issue 32885: identical pad faces fillet or not depending on the orientation of the sketch geometry.
# The file has two bodies that differ only in orientation; check both Fillet features.
import FreeCAD, os
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "32885", "SketchGeometryOrientationFilletBug.FCStd"))
for o in doc.Objects:
    o.touch()
doc.recompute()
out = {}
for n in ("Fillet", "Fillet001"):
    f = doc.getObject(n)
    good = "Invalid" not in f.State and not f.Shape.isNull() and f.Shape.isValid()
    base = f.BaseFeature
    dv = round(base.Shape.Volume - f.Shape.Volume, 4) if good else None
    print(n, "state", f.State, "edges", f.Base[1] if f.Base else None, "ok", good, "volume removed", dv)
    out[n] = good and dv and dv > 0
if all(out.values()):
    print("NOT_REPRODUCED (both orientations fillet)")
else:
    print("REPRODUCED (%s)" % ", ".join("%s=%s" % kv for kv in out.items()))
