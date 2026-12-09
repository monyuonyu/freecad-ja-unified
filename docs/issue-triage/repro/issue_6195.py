# Issue 6195: an arc's angle constraint of 250 degrees reads -110 degrees when it is switched
# to reference (driven), because the driven value is evaluated with atan2 in (-180, 180].
import math
import FreeCAD as App
import Part, Sketcher

doc = App.newDocument("i6195")
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
arc = Part.ArcOfCircle(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 10), 0, math.radians(250))
g = sk.addGeometry(arc, False)
c = sk.addConstraint(Sketcher.Constraint("Angle", g, math.radians(250)))
sk.solve()
sk.setDriving(c, False)
sk.solve()
driven = math.degrees(sk.Constraints[c].Value)
print("driven value:", driven)
print(("REPRODUCED driven angle %.3f instead of 250" % driven) if abs(driven - 250) > 1e-6
      else "NOT_REPRODUCED")
