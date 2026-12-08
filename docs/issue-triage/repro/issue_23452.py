# Issue 23452: external projection of a tapered pad's edge does not update when TaperAngle changes.
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("t")
body = doc.addObject("PartDesign::Body", "Body")
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = (doc.getObject("XY_Plane"), [""]); sk.MapMode = "FlatFace"
pts = [App.Vector(-10, -10, 0), App.Vector(10, -10, 0), App.Vector(10, 10, 0), App.Vector(-10, 10, 0)]
for i in range(4): sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
doc.recompute()
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 10; pad.TaperAngle = 0
doc.recompute()
top = [i for i, f in enumerate(pad.Shape.Faces, 1) if abs(f.CenterOfMass.z - 10) < 1e-6][0]
edge = [i for i, e in enumerate(pad.Shape.Edges, 1) if abs(e.CenterOfMass.z - 10) < 1e-6][0]
sk2 = body.newObject("Sketcher::SketchObject", "Sketch001")
sk2.AttachmentSupport = (doc.getObject("XY_Plane"), [""]); sk2.MapMode = "FlatFace"
sk2.addExternal("Pad", "Edge%d" % edge)
doc.recompute()
def ext_len():
    g = sk2.ExternalGeo[2]
    return g.length() if hasattr(g, "length") else (g.EndPoint - g.StartPoint).Length
def edge_len():
    return pad.Shape.getElement(sk2.ExternalGeometry[0][1][0]).Length
print("taper 0: edge len %.4f, projection len %.4f" % (edge_len(), ext_len()))
res = []
for ang in (5, 10, 0):
    pad.TaperAngle = ang
    doc.recompute()
    if not sk2.ExternalGeometry:
        print("taper %d: external reference dropped (sketch %s), stale projection len %.4f" % (ang, sk2.getStatusString(), ext_len()))
        res.append(False); continue
    print("taper %d: ref %s edge len %.4f, projection len %.4f, sketch %s" % (
        ang, sk2.ExternalGeometry[0][1], edge_len(), ext_len(), sk2.getStatusString()))
    res.append(abs(edge_len() - ext_len()) < 1e-6)
if not all(res):
    print("REPRODUCED: external projection did not follow the taper change")
else:
    print("NOT_REPRODUCED: projection follows TaperAngle")
