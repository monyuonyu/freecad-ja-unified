# Issue 17452: a second PartDesign fillet on an edge adjacent to a first fillet rounds an extra edge (Fillet_1)
# or fails with BRep_API: command not done (Fillet_2).
import os
import FreeCAD as App, Part
D = os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/17452/"
def info(sh):
    cyl = [f for f in sh.Faces if f.Surface.__class__.__name__ != "Plane"]
    return "faces=%d nonplanar=%d vol=%.3f valid=%s" % (len(sh.Faces), len(cyl), sh.Volume, sh.isValid())
out = []
for fn in ("Fillet_1", "Fillet_2"):
    doc = App.openDocument(D + fn + ".FCStd")
    body = [o for o in doc.Objects if o.TypeId == "PartDesign::Body"][0]
    f1 = doc.getObject("Fillet"); doc.recompute()
    print(fn, "Fillet base:", f1.Base[0].Name, f1.Base[1], "radius", f1.Radius, "->", info(f1.Shape))
    e = f1.Shape.Edges[3]
    print("  Edge4 of Fillet:", e.Curve.__class__.__name__, "len %.2f" % e.Length, e.Vertexes[0].Point, e.Vertexes[1].Point)
    f2 = body.newObject("PartDesign::Fillet", "Fillet001")
    f2.Base = (f1, ["Edge4"]); f2.Radius = f1.Radius
    doc.recompute()
    st = f2.getStatusString()
    print("  Fillet001:", st, info(f2.Shape) if not f2.Shape.isNull() else "null shape")
    out.append((fn, st, None if f2.Shape.isNull() else len([f for f in f2.Shape.Faces if f.Surface.__class__.__name__ != "Plane"]), len([f for f in f1.Shape.Faces if f.Surface.__class__.__name__ != "Plane"])))
print(out)
r1 = out[0][2] is not None and out[0][2] - out[0][3] > 2   # more than fillet face + corner patch added
r2 = out[1][2] is None
if r1 or r2: print("REPRODUCED: Fillet_1 extra rounded faces=%s, Fillet_2 failed=%s" % (r1, r2))
else: print("NOT_REPRODUCED")
