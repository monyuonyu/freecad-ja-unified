# Issue 7146: Part CrossSections on a wire (e.g. a circle) gives an empty compound.
# Checks Shape.slice() (CrossSection::slice, used by Part_CrossSections) on a circle wire
# cut by a plane through it; a plane section of an edge should give vertices.
import FreeCAD, Part
V = FreeCAD.Vector
w = Part.Wire(Part.makeCircle(10, V(0, 0, 0), V(0, 1, 0)))  # circle in the XZ plane
wires = w.slice(V(0, 0, 1), 0.0)                              # plane z=0 cuts it at x=+-10
sec = w.section(Part.makePlane(40, 40, V(-20, -20, 0)))      # reference: general section
print("slice wires:", len(wires), "section vertices:", len(sec.Vertexes))
if len(wires) == 0 and len(sec.Vertexes) == 2:
    print("REPRODUCED: slice() of a wire returns nothing although the plane cuts it at 2 points")
else:
    print("NOT_REPRODUCED: slice gave", len(wires), "wires")
