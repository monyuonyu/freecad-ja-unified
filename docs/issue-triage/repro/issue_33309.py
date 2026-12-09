# Issue 33309: PartDesign Draft of 45 deg on the end face of a hollow 40x40 profile (neutral plane = a side face)
# gives a broken end instead of a clean 45 deg miter. Compares the Draft result with the miter you get by cutting the
# base with the end-face plane turned 45 deg about its hinge line on the neutral plane (both signs, both sides).
import FreeCAD as App, Part, os
from FreeCAD import Vector, Rotation
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33309", "profil_40x40.FCStd"))
doc.recompute()
dr = doc.Draft
base = doc.Pocket.Shape
s = dr.Shape
print("Draft state", dr.State, "valid", s.isValid(), "solids", len(s.Solids), "faces", len(s.Faces), "vol %.1f" % s.Volume)
print("base vol %.1f faces %d" % (base.Volume, len(base.Faces)))
f4 = base.getElement(dr.Base[1][0]); f6 = base.getElement(dr.NeutralPlane[1][0])
p4 = f4.Surface; p6 = f6.Surface
n4 = f4.normalAt(*f4.Surface.parameter(f4.CenterOfMass)); n6 = f6.normalAt(*f6.Surface.parameter(f6.CenterOfMass))
print("draft face area %.1f normal %s, neutral normal %s" % (f4.Area, n4, n6))
axis = n4.cross(n6); axis.normalize()
# a point on the hinge line: the edge shared by both faces if any, else project
common = f4.common(f6)
pt = common.Vertexes[0].Point if common.Vertexes else f4.CenterOfMass
print("hinge axis", axis, "point", pt)
cands = []
for sign in (1, -1):
    n = Rotation(axis, 45 * sign).multVec(n4)
    face = Part.Face(Part.Plane(pt, n)).copy()
    big = Part.makePlane(2000, 2000, pt - 1000 * (Rotation(n, 0).multVec(Vector(0, 0, 0))), n)
    # build a square of the plane around pt
    u = axis; v = n.cross(u)
    w = Part.makePolygon([pt + 1000 * (a * u + b * v) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
    sq = Part.Face(w)
    for side in (1, -1):
        cut = base.cut(sq.extrude(n * 1000 * side))
        cands.append((sign, side, cut.Volume, cut.isValid()))
for c in cands:
    print("miter sign %+d side %+d vol %.1f valid %s" % c)
match = [c for c in cands if abs(c[2] - s.Volume) < 1.0]
ok = s.isValid() and len(s.Solids) == 1 and match
print("NOT_REPRODUCED (Draft equals a clean 45 deg miter)" if ok else "REPRODUCED (Draft result is not a clean 45 deg miter: vol %.1f, valid %s, solids %d)" % (s.Volume, s.isValid(), len(s.Solids)))
