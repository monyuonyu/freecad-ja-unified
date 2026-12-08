# Issue 22031: PartDesign Thickness fails ("BRep_API: command not done") on a filleted prism.
# Uses the minimal file from the issue (Prism -> Fillet -> Thickness). Check: recompute and see
# whether Thickness is valid.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/22031/22031_thickness_simple.FCStd")
doc.recompute(None, True, True)
t = doc.Thickness
print("Thickness state", t.State, "null", t.Shape.isNull())
if t.Shape.isNull() or "Invalid" in t.State or not t.Shape.isValid() or abs(t.Shape.Volume - doc.Fillet.Shape.Volume) < 1e-6:
    print("REPRODUCED: Thickness fails (state %s)" % t.State)
else:
    print("NOT_REPRODUCED: Thickness volume %.3f of %.3f" % (t.Shape.Volume, doc.Fillet.Shape.Volume))
