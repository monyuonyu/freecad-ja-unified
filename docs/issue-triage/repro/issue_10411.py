# Issue 10411: an arc with a large radius (901 m) cannot be dragged: movePoint raises
# "Not able to move point with the id and type: (0, 0)"
# Edge drag (PointPos 0) fails for both radii in FreeCADCmd; the check is whether the 901 m arc behaves differently from the 1 m one.
import FreeCAD, Part, Sketcher
V = FreeCAD.Vector
res = {}
for R in (1000.0, 901000.0):
    doc = FreeCAD.newDocument("a")
    sk = doc.addObject("Sketcher::SketchObject", "Sketch")
    arc = Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), 10), 0.2, 1.2)
    sk.addGeometry(arc, False)
    sk.addConstraint(Sketcher.Constraint("Radius", 0, R))
    doc.recompute()
    c = sk.Geometry[0].Location
    try:
        sk.moveGeometry(0, 0, c + V(R * 0.01, R * 0.02, 0), 0)
        ok = True
        print(R, "edge drag ok")
    except Exception as e:
        ok = False
        print(R, "drag failed:", e)
    try:
        sk.moveGeometry(0, 3, c + V(R * 0.01, R * 0.02, 0), 0)
        print(R, "center drag ok")
    except Exception as e:
        ok = False
        print(R, "center drag failed:", e)
    res[R] = ok
    FreeCAD.closeDocument(doc.Name)
print("REPRODUCED %r" % res if res[1000.0] and not res[901000.0] else "NOT_REPRODUCED %r" % res)
