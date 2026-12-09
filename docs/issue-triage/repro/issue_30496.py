# Issue 30496: after a BSpline's internal geometry (control-point circles, knots) is toggled off, it
# can no longer be toggled back on in 26.3/27.1 (it could in 1.1.4). Builds a sketch with a 5-pole
# BSpline, exposes its internal geometry, deletes it again, then exposes it again (the Python side of
# Sketcher_RestoreInternalAlignmentGeometry) and counts the internal-alignment geometries each time.
import FreeCAD as App, Part, Sketcher, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.newDocument("t")
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
V = App.Vector
pts = [V(0, 0, 0), V(10, 10, 0), V(20, 0, 0), V(30, 10, 0), V(40, 0, 0)]
bs = Part.BSplineCurve(); bs.buildFromPoles(pts, False, 3)
g = sk.addGeometry(bs, False)
doc.recompute()
def internal():
    return sum(1 for c in sk.Constraints if c.Type == "InternalAlignment")
n0 = internal()
sk.exposeInternalGeometry(g); doc.recompute(); n1 = internal()
sk.deleteUnusedInternalGeometry(g); doc.recompute(); n2 = internal()
sk.exposeInternalGeometry(g); doc.recompute(); n3 = internal()
P("internal alignment: start %d, exposed %d, deleted %d, re-exposed %d, geos %d" % (n0, n1, n2, n3, sk.GeometryCount))
ok = n1 > 0 and n2 < n1 and n3 == n1
P("NOT_REPRODUCED (internal geometry comes back: %d)" % n3 if ok else "REPRODUCED (exposed %d, deleted %d, re-exposed %d)" % (n1, n2, n3))
