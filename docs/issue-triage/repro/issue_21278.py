# Issue 21278: TangentPlane attachment (plane + vertex): position and orientation compared with FlatFace
import FreeCAD as App, Part
doc = App.newDocument()
box = doc.addObject("Part::Box", "Box"); box.Placement.Base = App.Vector(10, 20, 30)
doc.recompute()
xz = [o for o in doc.Objects if o.isDerivedFrom("App::Plane") and "XZ" in o.Role] if False else None
def att(support, mode):
    f = doc.addObject("Part::Feature", "A")
    f.addExtension("Part::AttachExtensionPython")
    f.AttachmentSupport = support; f.MapMode = mode
    doc.recompute()
    return f.Placement
# Face3 of the box is the y=20 face? find a face with normal along y
fi = [i for i, fc in enumerate(box.Shape.Faces) if abs(abs(fc.normalAt(0.5, 0.5).y) - 1) < 1e-9][0] + 1
face = box.Shape.Faces[fi - 1]
print("face", fi, "normal", face.normalAt(0.5, 0.5), "center", face.CenterOfMass)
# a vertex not on that face
vi = [i for i, v in enumerate(box.Shape.Vertexes) if abs(v.Point.y - face.CenterOfMass.y) > 1e-6][3] + 1
vp = box.Shape.Vertexes[vi - 1].Point
print("vertex", vi, vp)
flat = att([(box, "Face%d" % fi)], "FlatFace")
tan = att([(box, "Face%d" % fi), (box, "Vertex%d" % vi)], "TangentPlane")
rx = lambda p: p.Rotation.multVec(App.Vector(1, 0, 0)); rz = lambda p: p.Rotation.multVec(App.Vector(0, 0, 1))
print("FlatFace     base", flat.Base, "X", rx(flat), "Z", rz(flat))
print("TangentPlane base", tan.Base, "X", rx(tan), "Z", rz(tan))
proj = App.Vector(vp.x, face.CenterOfMass.y, vp.z)
issues = []
if (tan.Base - proj).Length > 1e-6: issues.append("origin not at the vertex projected onto the face (%s)" % proj)
if rz(tan).dot(rz(flat)) < 0: issues.append("normal flipped vs FlatFace")
if rx(tan).dot(rx(flat)) < 0: issues.append("local X reversed vs FlatFace")
print(("REPRODUCED: " + "; ".join(issues)) if issues else "NOT_REPRODUCED: TangentPlane at the projected vertex, same axes as FlatFace")

# The report uses the XZ plane of an origin (App::Plane) + a vertex.
part = doc.addObject("App::Part", "P")
doc.recompute()
xz = [o for o in part.Origin.OriginFeatures if o.Role == "XZ_Plane"][0]
flat2 = att([(xz, "")], "FlatFace")
tan2 = att([(xz, ""), (box, "Vertex%d" % vi)], "TangentPlane")
print("XZ FlatFace     base", flat2.Base, "X", rx(flat2), "Z", rz(flat2))
print("XZ TangentPlane base", tan2.Base, "X", rx(tan2), "Z", rz(tan2))
proj2 = App.Vector(vp.x, 0, vp.z)
iss2 = []
if (tan2.Base - proj2).Length > 1e-6: iss2.append("origin not at the vertex projected onto XZ (%s)" % proj2)
if rz(tan2).dot(rz(flat2)) < 0: iss2.append("normal flipped vs FlatFace")
if rx(tan2).dot(rx(flat2)) < 1 - 1e-9: iss2.append("local X differs from FlatFace (%s vs %s)" % (rx(tan2), rx(flat2)))
print(("REPRODUCED (XZ plane): " + "; ".join(iss2)) if iss2 else "NOT_REPRODUCED (XZ plane)")
