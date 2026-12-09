# Issue 32263: sketch with a line symmetric about the V axis whose ends are on an arc centred at the origin.
# True state: 1 DoF (the line can slide up/down along the arc); the Symmetric constraint is partly redundant.
# Bug: the sketch is reported redundant on the Radius and as fully constrained at the same time.
import os
import glob, FreeCAD as App
f = glob.glob(os.environ.get("TRIAGE_PILOT", ".") + "/data/32263/x/*.FCStd")[0]
d = App.openDocument(f)
s = d.getObject("Sketch")
r = s.solve()
print("solve()=%d redundant=%s conflicting=%s FullyConstrained=%s" % (r, s.RedundantConstraints, s.ConflictingConstraints, s.FullyConstrained))
# Does the geometry still move? try moving the line start point vertically
before = s.Geometry[0].StartPoint
try:
    s.moveGeometry(0, 1, App.Vector(before.x, before.y + 0.5, 0), False)
except Exception as e:
    print("move failed:", e)
after = s.Geometry[0].StartPoint
print("line start before", before, "after drag", after)
moved = (after - before).Length > 1e-3
if s.FullyConstrained and moved:
    print("REPRODUCED: reported fully constrained (and redundant) although the line still moves")
elif s.FullyConstrained and s.RedundantConstraints:
    print("REPRODUCED: reported fully constrained and redundant at the same time")
else:
    print("NOT_REPRODUCED")
