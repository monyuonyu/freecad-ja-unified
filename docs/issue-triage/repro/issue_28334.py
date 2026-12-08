# Issue 28334: SketchObject.getConstruction() for external geometry does not follow the
# defining flag that setConstruction() changes (setConstruction(ext, on) sets Defining = not on).
import FreeCAD as App
import Part, Sketcher

doc = App.newDocument("i28334")
s1 = doc.addObject("Sketcher::SketchObject", "Sketch")
s1.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 5))
s2 = doc.addObject("Sketcher::SketchObject", "Sketch001")
s2.addGeometry(Part.LineSegment(App.Vector(-10, -10, 0), App.Vector(10, -10, 0)))
doc.recompute()
s2.addExternal("Sketch", "Edge1")  # non-defining (construction) external
doc.recompute()
res = {}
res["nondefining_get"] = s2.getConstruction(-3)
s2.setConstruction(-3, False)  # make it defining (a real edge of the sketch)
doc.recompute()
res["after_set_False_get"] = s2.getConstruction(-3)
res["after_set_False_edges"] = len(s2.Shape.Edges)
s2.setConstruction(-3, True)
doc.recompute()
res["after_set_True_get"] = s2.getConstruction(-3)
res["after_set_True_edges"] = len(s2.Shape.Edges)
print(res)
bad = []
if res["after_set_False_get"] is not False:
    bad.append("getConstruction=%r after setConstruction(ext, False)" % res["after_set_False_get"])
if res["after_set_True_get"] is not True:
    bad.append("getConstruction=%r after setConstruction(ext, True)" % res["after_set_True_get"])
print(("REPRODUCED " + "; ".join(bad)) if bad else "NOT_REPRODUCED")
