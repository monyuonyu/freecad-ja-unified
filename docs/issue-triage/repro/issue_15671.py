# Issue 15671: SubShapeBinder of a sketch drops the sketch's points in the reporter's file
# (but keeps them in a fresh document).
import os
import FreeCAD, Part
doc = FreeCAD.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b42/15671/Core.FCStd")
doc.recompute()
def free_pts(sh):
    ev = set()
    for e in sh.Edges:
        for v in e.Vertexes: ev.add(tuple(round(c, 6) for c in v.Point))
    return [v for v in sh.Vertexes if tuple(round(c, 6) for c in v.Point) not in ev]
lost = []
body = doc.getObject("Body")
for sk in [o for o in doc.Objects if o.TypeId == "Sketcher::SketchObject"]:
    npts = len([g for g in sk.Geometry if isinstance(g, Part.Point)])
    fp = len(free_pts(sk.Shape))
    if npts == 0: continue
    b = body.newObject("PartDesign::SubShapeBinder", "T_" + sk.Name)
    b.Support = [(sk, ("",))]
    doc.recompute()
    bf = len(free_pts(b.Shape))
    print("sketch %s: Part.Point geos %d, free vertexes in sketch shape %d, in binder %d" % (sk.Name, npts, fp, bf))
    if bf < fp: lost.append(sk.Name)
d2 = FreeCAD.newDocument("fresh")
bd = d2.addObject("PartDesign::Body", "Body")
sk = bd.newObject("Sketcher::SketchObject", "Sk")
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(0,0,0), FreeCAD.Vector(10,0,0)))
sk.addGeometry(Part.Point(FreeCAD.Vector(5,5,0)))
d2.recompute()
bb = bd.newObject("PartDesign::SubShapeBinder", "B"); bb.Support = [(sk, ("",))]
d2.recompute()
print("fresh control: sketch free", len(free_pts(sk.Shape)), "binder free", len(free_pts(bb.Shape)))
bb.MakeFace = False; d2.recompute()
print("fresh control with MakeFace=False: binder free", len(free_pts(bb.Shape)))
if lost:
    print("REPRODUCED: binder lost points of", lost)
else:
    print("NOT_REPRODUCED")
# cause check: Part::Feature::simplifyCompound() returns the single edge/wire of the compound
for label, geos in (("1 line + point", [((0,0),(10,0))]), ("2 separate lines + point", [((0,0),(10,0)), ((0,5),(10,5))])):
    s = bd.newObject("Sketcher::SketchObject", "C")
    for a, b in geos:
        s.addGeometry(Part.LineSegment(FreeCAD.Vector(a[0], a[1], 0), FreeCAD.Vector(b[0], b[1], 0)))
    s.addGeometry(Part.Point(FreeCAD.Vector(5, 8, 0)))
    d2.recompute()
    g = Part.getShape(s, "", needSubElement=True)
    print("cause check %-26s sketch vertexes %d -> getShape(needSubElement) %s with %d vertexes" % (label, len(s.Shape.Vertexes), g.ShapeType, len(g.Vertexes)))
