# Issue 26585: external projection of an arc (Sketch.Edge3) onto a perpendicular sketch is misplaced.
# Expected: a segment covering the arc's X extent (the sketch plane is XZ, so local x = global X).
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/26585/doc.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
e = doc.Sketch.Shape.Edge3
bb = e.BoundBox
print("Edge3:", e.Curve, "params", e.FirstParameter, e.LastParameter)
print("expected X range: %.4f .. %.4f" % (bb.XMin, bb.XMax))
s = doc.Sketch001
proj = s.ExternalGeo[2]
xs = sorted([proj.StartPoint.x, proj.EndPoint.x])
print("projected segment X range: %.4f .. %.4f" % tuple(xs))
off = max(abs(xs[0] - bb.XMin), abs(xs[1] - bb.XMax))
if off > 1e-4:
    print("REPRODUCED: projection misplaced by up to %.4f" % off)
else:
    print("NOT_REPRODUCED: projection matches the arc's extent")
