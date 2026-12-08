# Issue 34630 (PR 34660): a SubShapeBinder made with MakeFace on a sketch holding a circle and an
# open line drops the open line (FaceMakerBuildFace returns faces only and throws nothing).
# Check: binder of the whole sketch, MakeFace on; count the edges of the binder shape that are not
# on a face, compared with the open line in the sketch.
import FreeCAD, Part, Sketcher
doc = FreeCAD.newDocument("t34630")
body = doc.addObject("PartDesign::Body", "Body")
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.addGeometry(Part.Circle(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(0, 0, 1), 10))
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(20, 0, 0), FreeCAD.Vector(40, 10, 0)))
doc.recompute()
b = doc.addObject("PartDesign::SubShapeBinder", "Binder")
b.Support = [(sk, ("",))]
b.MakeFace = True
doc.recompute()
s = b.Shape
loose = [e for e in s.Edges if not any(e.isSame(fe) for f in s.Faces for fe in f.Edges)]
print("Version", b._Version, "faces", len(s.Faces), "edges", len(s.Edges), "loose edges", len(loose))
if len(s.Faces) >= 1 and len(loose) == 0:
    print("REPRODUCED: the open line is dropped from the binder (MakeFace on)")
else:
    print("NOT_REPRODUCED: faces %d, loose edges %d" % (len(s.Faces), len(loose)))
