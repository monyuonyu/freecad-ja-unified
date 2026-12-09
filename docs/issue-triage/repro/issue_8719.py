# Issue 8719: a sketch attached "FlatFace" to Face2 of a loft (a planar BSplineSurface) comes out
# orthogonal to the face instead of lying in it. Opens the issue's file and compares the sketch normal
# with the face normal (and checks Face2 is planar). Also prints the face Location: getPlanarFaceInfo (Attacher.cpp)
# reads BRep_Tool::Surface(face, loc) but never applies loc to the plane from GeomLib_IsPlanarSurface.
import os, FreeCAD, Part
p = os.path.join(os.environ["TRIAGE_DL"], "8719", "MinimalSketchOnFace_cb.FCStd")
doc = FreeCAD.openDocument(p)
doc.recompute()
for o in doc.Objects:
    if o.TypeId == "Sketcher::SketchObject":
        print(o.Name, "Support", [(s[0].Name, s[1]) for s in o.AttachmentSupport] if o.AttachmentSupport else None,
              "Mode", o.MapMode)
sk = None
for o in doc.Objects:
    if o.TypeId == "Sketcher::SketchObject" and o.AttachmentSupport and o.AttachmentSupport[0][0].Name == "AdditiveLoft":
        sk = o
loft = doc.getObject("AdditiveLoft")
faces = [loft.Shape.getElement(n) for n in (sk.AttachmentSupport[0][1] if sk else ("Face2",))]
f = faces[0]
print("face surface", type(f.Surface).__name__, "isPlanar", f.isPlanar() if hasattr(f, "isPlanar") else "?")
u0, u1, v0, v1 = f.ParameterRange
print("face Location (Placement)", f.Placement, "-> local normal", f.Placement.Rotation.inverted().multVec(FreeCAD.Vector(0,0,1)))
fn = f.normalAt(0.5 * (u0 + u1), 0.5 * (v0 + v1))
# fresh sketch attached FlatFace to the same face
sk2 = doc.addObject("Sketcher::SketchObject", "Probe")
sk2.AttachmentSupport = [(loft, sk.AttachmentSupport[0][1] if sk else ("Face2",))]
sk2.MapMode = "FlatFace"
doc.recompute()
for s in ([sk] if sk else []) + [sk2]:
    n = s.Placement.Rotation.multVec(FreeCAD.Vector(0, 0, 1))
    c = abs(n.dot(fn))
    print(s.Name, "normal", n, "face normal", fn, "|cos| %.6f" % c, "state", s.State)
n = sk2.Placement.Rotation.multVec(FreeCAD.Vector(0, 0, 1))
if abs(abs(n.dot(fn)) - 1) > 1e-6:
    print("REPRODUCED FlatFace sketch normal not along the face normal (|cos| %.4f)" % abs(n.dot(fn)))
else:
    print("NOT_REPRODUCED FlatFace sketch lies in the face")
