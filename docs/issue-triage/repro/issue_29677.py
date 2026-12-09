# Issue 29677: Sketcher external geometry projected wrongly.
# Sketch044 projects Pocket006 Edge17 (a planar BSpline in a plane perpendicular to the sketch).
# The projected line must join the projected end points of the edge; on the bad build it is horizontal.
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/29677/geometry_issue.FCStd")
s = d.getObject("Sketch044")
s.touch(); d.recompute()
obj, subs = s.ExternalGeometry[0]
e = obj.Shape.getElement(subs[0])
a, b = e.Vertexes[0].Point, e.Vertexes[-1].Point
inv = s.getGlobalPlacement().inverse()
a, b = inv.multVec(a), inv.multVec(b)
a.z = b.z = 0
g = s.ExternalGeo[2]
p, q = g.StartPoint, g.EndPoint
print("expected ends:", a, b)
print("projected    :", p, q)
err = min((p - a).Length + (q - b).Length, (p - b).Length + (q - a).Length)
print("endpoint error: %.3f mm" % err)
# face projection (Sketch043): the long edge
s3 = d.getObject("Sketch043"); s3.touch(); d.recompute()
g3 = s3.ExternalGeo[9]
print("Sketch043 edge9:", g3.StartPoint, g3.EndPoint, "(source edge ends at y=74.0 and y=-53.54)")
print("REPRODUCED: projected line does not join the edge end points" if err > 1e-3 else "NOT_REPRODUCED")
