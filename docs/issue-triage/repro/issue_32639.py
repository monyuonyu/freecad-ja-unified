# PR 32639: Sketcher convertToNURBS on a geometry that is already a B-spline rebuilds it and
# strips its internal alignment constraints (control-point circles, knots).
# Check: B-spline + exposeInternalGeometry, then convertToNURBS on the spline; compare constraints.
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("pr32639")
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
sk.addGeometry(Part.LineSegment(App.Vector(-10, -10, 0), App.Vector(-10, 10, 0)), False)
sp = Part.BSplineCurve()
sp.interpolate([App.Vector(0, 0, 0), App.Vector(10, 20, 0), App.Vector(30, 0, 0)])
sk.addGeometry(sp, False)
sk.exposeInternalGeometry(1)
doc.recompute()
before_c = len(sk.Constraints); before_g = len(sk.Geometry)
internal_before = sum(1 for c in sk.Constraints if c.Type == "InternalAlignment")
sk.convertToNURBS(1)
doc.recompute()
after_c = len(sk.Constraints); after_g = len(sk.Geometry)
internal_after = sum(1 for c in sk.Constraints if c.Type == "InternalAlignment")
print("constraints %d -> %d, InternalAlignment %d -> %d, geometry %d -> %d"
      % (before_c, after_c, internal_before, internal_after, before_g, after_g))
if internal_after < internal_before or after_c != before_c:
    print("REPRODUCED: convertToNURBS on an existing B-spline dropped constraints")
else:
    print("NOT_REPRODUCED: constraints kept")
