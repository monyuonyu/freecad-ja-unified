# Issue 22031: PartDesign Thickness fails ("BRep_API: command not done") on a filleted prism.
# Uses the minimal file from the issue (Prism -> Fillet -> Thickness). Check: recompute and see
# whether Thickness is valid.
import os, time, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/22031/22031_thickness_simple.FCStd")
t0 = time.time()
for o in doc.Objects:
    o.touch()
doc.recompute()
print("recompute %.1f s" % (time.time() - t0))
t = doc.Thickness
import time
print("Thickness state", t.State, "null", t.Shape.isNull())
if not t.Shape.isNull():
    print("valid", t.Shape.isValid(), "solids", len(t.Shape.Solids), "vol %.3f fillet vol %.3f" % (t.Shape.Volume, doc.Fillet.Shape.Volume))
if t.Shape.isNull() or "Invalid" in t.State or not t.Shape.isValid() or abs(t.Shape.Volume - doc.Fillet.Shape.Volume) < 1e-6:
    print("REPRODUCED: Thickness fails (state %s)" % t.State)
else:
    print("NOT_REPRODUCED: Thickness volume %.3f of %.3f" % (t.Shape.Volume, doc.Fillet.Shape.Volume))
