# Issue 34544: Sketcher fillet between two lines fails with "Not able to fillet curves with ids (12, 2)"
# in the reporter's Sketch004 (lines joined to a split construction line by Tangent constraints since #31746).
# Check: run the exact fillet call from the report on the attached file; an exception is the bug.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/34544/SketcherFilletFAIL.fcstd")
s = doc.getObject("Sketch004")
doc.recompute()
n_geo, n_con = s.GeometryCount, s.ConstraintCount
print("Sketch004 geometry %d constraints %d" % (n_geo, n_con))
for i in (2, 12):
    g = s.Geometry[i]
    print("  geo %d %s %s -> %s" % (i, type(g).__name__, getattr(g, "StartPoint", None), getattr(g, "EndPoint", None)))
for c in s.Constraints:
    if c.First in (2, 12) or c.Second in (2, 12):
        print("  constraint %s %d/%d %d/%d" % (c.Type, c.First, c.FirstPos, c.Second, c.SecondPos))
try:
    s.fillet(12, 2, FreeCAD.Vector(6.360594, 24.618956, 0), FreeCAD.Vector(19.965097, 15.0, 0), 9.618956, True, True, False)
    doc.recompute()
    print("NOT_REPRODUCED: fillet added, geometry %d -> %d" % (n_geo, s.GeometryCount))
except Exception as e:
    print("REPRODUCED: fillet failed: %s" % e)
