# Issue 23959: changing VarSet values updates the sketches but not the loft until
# the file is saved and reopened.
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/23959/x/Parametric Trapazoidal Solid.FCStd")
doc.recompute()
vs = doc.VarSet
props = ["baseWidth", "baseDepth", "wallThickness", "Height"]
print("varset:", [(p, getattr(vs, p)) for p in props])
def snap():
    return (round(doc.AdditiveLoft.Shape.Volume, 3), doc.AdditiveLoft.Shape.BoundBox)
v0 = snap(); print("loft before:", v0)
vs.baseWidth = vs.baseWidth.Value + 10
vs.wallThickness = vs.wallThickness.Value + 2
vs.Height = vs.Height.Value + 20
doc.recompute()
v1 = snap(); print("loft after varset change + recompute:", v1)
# reference: save, reopen and recompute
import tempfile, os
fn = os.path.join(tempfile.mkdtemp(), "t.FCStd")
doc.saveAs(fn); App.closeDocument(doc.Name)
d2 = App.openDocument(fn); d2.recompute()
v2 = (round(d2.AdditiveLoft.Shape.Volume, 3), d2.AdditiveLoft.Shape.BoundBox); print("after save+reopen:", v2)
if v1[0] == v0[0] or v1[0] != v2[0]:
    print("REPRODUCED: loft did not follow the VarSet change until reopen")
else:
    print("NOT_REPRODUCED: loft follows the VarSet change immediately")
