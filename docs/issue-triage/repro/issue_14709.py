# Issue 14709: an arc of ellipse whose major and minor axes get an Equal constraint fails to solve
# ("Solver failed to converge"), while a full ellipse with the same constraint solves.
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("t14709")
res = {}
for kind in ("ellipse", "arc"):
    sk = doc.addObject("Sketcher::SketchObject", "Sk_" + kind)
    ell = Part.Ellipse(App.Vector(20, 0, 0), App.Vector(0, 10, 0), App.Vector(0, 0, 0))
    g = ell if kind == "ellipse" else Part.ArcOfEllipse(ell, 0.3, 2.6)
    sk.addGeometry(g, False)
    sk.exposeInternalGeometry(0)
    lines = [i for i, x in enumerate(sk.Geometry) if isinstance(x, Part.LineSegment)]
    print(kind, "geometry", [type(x).__name__ for x in sk.Geometry], "axis lines", lines)
    sk.addConstraint(Sketcher.Constraint("Equal", lines[0], lines[1]))
    r = sk.solve()
    doc.recompute()
    e = sk.Geometry[0]
    print(kind, "solve()", r, "valid", sk.isValid(), "major %.4f minor %.4f" % (e.MajorRadius, e.MinorRadius),
          "conflicting", sk.ConflictingConstraints, "malformed", sk.MalformedConstraints)
    res[kind] = (r == 0 and abs(e.MajorRadius - e.MinorRadius) < 1e-6)
print("results", res)
if res["ellipse"] and not res["arc"]:
    print("REPRODUCED (arc of ellipse with equal axes does not solve, full ellipse does)")
elif all(res.values()):
    print("NOT_REPRODUCED (both solve to a circle-like ellipse)")
else:
    print("REPRODUCED? unexpected: both fail", res)
