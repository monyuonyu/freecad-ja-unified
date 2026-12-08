# Issue 31606: SketchObject.addSymmetric() from Python cannot ask for the Symmetric constraints
# the GUI tool adds (C++ addSymmetric has a 4th argument addSymmetryConstraints, the binding parses 3).
import FreeCAD as App, Part, Sketcher
V = App.Vector
doc = App.newDocument("s31606")
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
axis = sk.addGeometry(Part.LineSegment(V(0,-5,0), V(0,5,0)), True)
line = sk.addGeometry(Part.LineSegment(V(2,0,0), V(3,1,0)), False)
try:
    sk.addSymmetric([line], axis, 0, True)
    accepted = True
except Exception as e:
    print("4-argument call refused:", e)
    accepted = False
doc.recompute()
types = [c.Type for c in sk.Constraints]
print("constraints", types)
if accepted and "Symmetric" in types:
    print("NOT_REPRODUCED: addSymmetric(..., True) adds Symmetric constraints")
else:
    print("REPRODUCED: no way to get Symmetric constraints from addSymmetric in Python")
