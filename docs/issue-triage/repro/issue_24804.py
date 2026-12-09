# Issue 24804: symmetric Pocket "UpToFirst" from a sketch in the middle of a cup
# does not stop at the inner wall but cuts into the wall.
import os
import FreeCAD as App, Part
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/24804/x/Failed_Grove_Inside_Cup.FCStd")
doc.recompute()
p = doc.Pocket
print("Pocket Type=%s SideType=%s state=%s" % (p.Type, p.SideType, p.State))
rev = doc.Revolution.Shape
removed = rev.cut(p.Shape)
bb = removed.BoundBox
x = (bb.XMin + bb.XMax) / 2; z = (bb.ZMin + bb.ZMax) / 2
# where is the inner wall along +y at this x,z?  intersect a line with the cup material
line = Part.makeLine(App.Vector(x, 0, z), App.Vector(x, 30, z))
segs = sorted((min(v.Y for v in e.Vertexes), max(v.Y for v in e.Vertexes)) for e in rev.common(line).Edges)
print("cup material along +y at x=%.2f z=%.2f:" % (x, z), [(round(a, 3), round(b, 3)) for a, b in segs])
inner = min(a for a, b in segs if a > 0.01) if any(a > 0.01 for a, b in segs) else None
print("removed region y range: %.3f .. %.3f" % (bb.YMin, bb.YMax))
if inner is not None and bb.YMax > inner + 1e-3:
    print("REPRODUCED: pocket goes past the inner wall (y=%.3f) to y=%.3f" % (inner, bb.YMax))
else:
    print("NOT_REPRODUCED")
