# Issue 26980: a line attached to a projected (external) line - coincident to its start and
# point-on-object - collapses to a point when a Horizontal constraint is added.
import os
import FreeCAD as App, Part, Sketcher
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/26980/doc.FCStd")
doc.recompute()
s = doc.Sketch001
e = s.ExternalGeo[2]
print("external -3: start y=%r end y=%r" % (e.StartPoint.y, e.EndPoint.y))
a = e.StartPoint
g = s.addGeometry(Part.LineSegment(App.Vector(a.x, a.y, 0), App.Vector(a.x + 100, a.y + 0.5, 0)), False)
s.addConstraint(Sketcher.Constraint("Coincident", g, 1, -3, 1))
s.addConstraint(Sketcher.Constraint("PointOnObject", g, 2, -3))
r1 = s.solve(); doc.recompute()
L1 = s.Geometry[g].length()
s.addConstraint(Sketcher.Constraint("Horizontal", g))
r2 = s.solve(); doc.recompute()
L2 = s.Geometry[g].length()
print("solve before/after horizontal:", r1, r2, "length before %.6f after %.6f" % (L1, L2))
print("redundant:", s.RedundantConstraints if hasattr(s, "RedundantConstraints") else "?",
      "conflicting:", s.ConflictingConstraints if hasattr(s, "ConflictingConstraints") else "?")
# order used by the line tool's auto-constraints: horizontal is added together with the others
g2 = s.addGeometry(Part.LineSegment(App.Vector(a.x, a.y, 0), App.Vector(a.x + 100, a.y, 0)), False)
s.addConstraint([Sketcher.Constraint("Horizontal", g2),
                 Sketcher.Constraint("Coincident", g2, 1, -3, 1),
                 Sketcher.Constraint("PointOnObject", g2, 2, -3)])
r3 = s.solve(); doc.recompute()
L3 = s.Geometry[g2].length()
print("all-at-once: solve", r3, "length %.6f" % L3)
L2 = min(L2, L3)
if L2 < 1e-6 and L1 > 1e-3:
    print("REPRODUCED: line collapsed to a point after Horizontal")
else:
    print("NOT_REPRODUCED: line kept its length")
