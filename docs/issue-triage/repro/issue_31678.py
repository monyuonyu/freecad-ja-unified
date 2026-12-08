# Issue 31678: projecting (external geometry) a B-spline drawn in the YZ plane into a sketch in the
# XZ plane gives a point instead of a line (the spline is seen edge-on; its projection is a segment).
# Check: build the reporter's spline (from the attached macro's numbers) in a YZ sketch, add it as
# external geometry of an XZ sketch, and look at the projected external geometry's extent.
import FreeCAD, Part, Sketcher
doc = FreeCAD.newDocument("i31678")
s1 = doc.addObject("Sketcher::SketchObject", "Sketch")
s1.Placement = FreeCAD.Placement(FreeCAD.Vector(), FreeCAD.Rotation(0.5, 0.5, 0.5, 0.5))  # YZ plane
V = FreeCAD.Vector
poles = [V(-41.134758, 4.69858217), V(-35.90425491, -30.31914711), V(-6.02836704, -43.9716301),
         V(25.26595497, -28.72340202), V(33.86524963, 6.91489744)]
bs = Part.BSplineCurve(poles, [4, 1, 4], [0.0, 1.0, 2.0], False, 3, [1.0] * 5, False)
s1.addGeometry(bs, False)
s2 = doc.addObject("Sketcher::SketchObject", "Sketch001")
s2.Placement = FreeCAD.Placement(FreeCAD.Vector(), FreeCAD.Rotation(FreeCAD.Vector(1, 0, 0), 90))  # XZ plane
doc.recompute()
s2.addExternal("Sketch", "Edge1")
doc.recompute()
ext = s2.ExternalGeo[2:] if len(s2.ExternalGeo) > 2 else []
print("spline in 3D bbox", s1.Shape.BoundBox)
print("external geos", [type(g).__name__ for g in ext])
spans = []
for g in ext:
    e = g.toShape()
    bb = e.BoundBox
    spans.append(max(bb.XLength, bb.YLength))
    print("  %s length %.4f bbox %s" % (type(g).__name__, e.Length, bb))
# the spline spans y from about -44 to 7 in its sketch -> in 3D along Z; in the XZ sketch the projection is
# a segment along the sketch's Y (global Z) of length about 51
if not spans:
    print("REPRODUCED: no external geometry created")
elif max(spans) < 1e-3:
    print("REPRODUCED: projection degenerates to a point (extent %.6f)" % max(spans))
else:
    print("NOT_REPRODUCED: projection extent %.3f" % max(spans))
