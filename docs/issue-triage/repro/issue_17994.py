# Issue 17994: arc (centre on origin) + line + coincident + symmetric about X axis:
# sketch reported redundant in some positions, under-constrained in others.
import os
import FreeCAD as App
f = os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/17994/test-redundent-2.FCStd"
d = App.openDocument(f); d.recompute()
s = d.getObject("Sketch")
r0 = s.solve(); red0 = list(s.RedundantConstraints)
print("as loaded: solve", r0, "redundant", red0, flush=True)
# rebuild from scratch in a generic (non-symmetric) start position
import Part, Sketcher
s2 = d.addObject("Sketcher::SketchObject", "S2")
s2.addGeometry(Part.LineSegment(App.Vector(-30, 5, 0), App.Vector(10, 12, 0)))
s2.addGeometry(Part.ArcOfCircle(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 15), -1.0, 0.8))
s2.addConstraint(Sketcher.Constraint("Coincident", 1, 2, 0, 2))
s2.addConstraint(Sketcher.Constraint("Coincident", 1, 3, -1, 1))
r1 = s2.solve(); red1 = list(s2.RedundantConstraints)
s2.addConstraint(Sketcher.Constraint("Symmetric", 0, 2, 1, 1, -1))
r2 = s2.solve(); red2 = list(s2.RedundantConstraints)
r3 = s2.solve(); red3 = list(s2.RedundantConstraints)
print("fresh: before symmetric", r1, red1, "after symmetric", r2, red2, "re-solve", r3, red3, flush=True)
if red0 or red2 or red3:
    print("REPRODUCED: redundancy reported depends on the configuration:", red0, red2, red3)
else:
    print("NOT_REPRODUCED")
