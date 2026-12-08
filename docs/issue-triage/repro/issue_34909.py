# Issue 34909: with OCC 8, Shape.Volume of a solid made by extruding a face bounded by an arc of
# parabola is wrong for some directions of the parabola's axis (face.Area*h and a fine mesh agree).
# Check: for several axis directions, solid.Volume must equal face.Area*h (and the exact value).
import math, FreeCAD, Part
from FreeCAD import Vector as V
f, u1, u2, h = 15.75, -26.56, 30.75, 10.0
exact = (u2 - u1) ** 3 / (24 * f) * h
print("OCC", Part.OCC_VERSION, "exact %.3f" % exact)
bad = []
for deg in (0, 15, 30, 45, 90, 150, 165, 180):
    p = Part.Parabola(); p.Focal = f
    a = math.radians(deg); p.XAxis = V(math.cos(a), math.sin(a), 0)
    arc = Part.ArcOfParabola(p, u1, u2).toShape()
    chord = Part.LineSegment(arc.Vertexes[-1].Point, arc.Vertexes[0].Point).toShape()
    face = Part.Face(Part.Wire([arc, chord]))
    solid = face.extrude(V(0, 0, h))
    err = solid.Volume - exact
    print("axis %3d: face.Area*h %.3f solid.Volume %.3f err %+.3f" % (deg, face.Area * h, solid.Volume, err))
    if abs(err) > 0.01 * exact * 0.01:  # > 0.01 %
        bad.append(deg)
if bad:
    print("REPRODUCED: Shape.Volume wrong for axis angles %s" % bad)
else:
    print("NOT_REPRODUCED: Shape.Volume matches the exact value for every axis angle")
