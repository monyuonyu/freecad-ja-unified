# Issue 21937: PartDesign Thickness / Chamfer / Fillet on a body made of two pads that only touch (a compound of two
# solids) fail with "TopoShapeExpansion.cpp: Null input shape". Opens the reporter's file and tries Thickness on
# every face and prints the verdict for Thickness first; then tries Chamfer and Fillet on every face (all its edges).
# With OCC 8.0.1 the Chamfer on Face2 crashes inside OCC (ChFi3d_Builder -> TopOpeBRepBuild, see issue 25868), so the
# process may die after the verdict line.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "21937", "thickness-compound-bug.FCStd"))
doc.recompute()
body = doc.getObject("Body"); tip = body.Tip; sh = tip.Shape
print("tip", tip.Name, "solids", len(sh.Solids), "faces", len(sh.Faces), "vol %.1f" % sh.Volume, flush=True)
def attempt(kind, sub):
    f = doc.addObject("PartDesign::" + kind, kind)
    body.addObject(f)
    f.Base = (tip, [sub])
    if kind == "Thickness":
        f.Value = 0.5
    elif kind == "Chamfer":
        f.Size = 0.3
    else:
        f.Radius = 0.3
    doc.recompute()
    ok = "Invalid" not in f.State and not f.Shape.isNull() and f.Shape.isValid() and abs(f.Shape.Volume - sh.Volume) > 1e-6
    body.removeObject(f); doc.removeObject(f.Name); body.Tip = tip
    doc.recompute()
    return ok
faces = ["Face%d" % (i + 1) for i in range(len(sh.Faces))]
tfail = [s for s in faces if not attempt("Thickness", s)]
print("Thickness fails on", tfail, flush=True)
if tfail:
    print("REPRODUCED (Thickness fails on %d/%d faces of the two-solid body)" % (len(tfail), len(faces)), flush=True)
else:
    print("NOT_REPRODUCED (Thickness works on every face)", flush=True)
for kind in ("Chamfer", "Fillet"):
    for s in faces:
        print(kind, s, "ok" if attempt(kind, s) else "FAIL", flush=True)
