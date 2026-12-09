# Issue 26209: TechDraw.findShapeOutline() on Pocket.Face9 returns only part of the face outline.
# Check: the XY bounding box of the returned outline vs. the face's own XY bounding box.
import os
import FreeCAD as App, Part, TechDraw
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/26209/double_spline_sweep_cut.FCStd")
sub = d.Pocket.Shape.Face9
# Face.BoundBox is inflated by huge vertex tolerances (up to 2119 mm) in this shape, so take
# the extent from points sampled on the face's edges instead.
pts = [p for e in sub.Edges for p in e.discretize(50)]
class _B: pass
fb = _B(); fb.XMin = min(p.x for p in pts); fb.XMax = max(p.x for p in pts); fb.YMin = min(p.y for p in pts); fb.YMax = max(p.y for p in pts)
print("face9 edge-sampled XY extent: %.3f..%.3f, %.3f..%.3f" % (fb.XMin, fb.XMax, fb.YMin, fb.YMax))
print("max vertex tolerance in Pocket shape: %.3f" % max(v.Tolerance for v in d.Pocket.Shape.Vertexes))
try:
    w = TechDraw.findShapeOutline(sub, 1, App.Vector(0, 0, 1))
except Exception as e:
    print("REPRODUCED: findShapeOutline raised", e); raise SystemExit
if w is None or w.isNull():
    print("REPRODUCED: null outline"); raise SystemExit
wb = w.BoundBox
print("outline XY bbox: %.3f..%.3f, %.3f..%.3f  closed=%s edges=%d" % (wb.XMin, wb.XMax, wb.YMin, wb.YMax, w.isClosed(), len(w.Edges)))
try:
    fa = Part.Face(w).Area
except Exception as e:
    fa = None
print("area enclosed by outline:", fa)
dev = max(abs(wb.XMin - fb.XMin), abs(wb.XMax - fb.XMax), abs(wb.YMin - fb.YMin), abs(wb.YMax - fb.YMax))
if dev > 0.5 or not w.isClosed():
    print("REPRODUCED: outline does not cover the face (bbox off by %.3f, closed=%s)" % (dev, w.isClosed()))
else:
    print("NOT_REPRODUCED: outline matches the face extent (bbox dev %.4f)" % dev)
