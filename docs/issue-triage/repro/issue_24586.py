# Issue 24586: a reference to a feature that is suppressed when the file is saved is lost on reload.
# Case: Pad -> Pad001 (suppressed) ; Sketch002 attached to a face of Pad001; Chamfer on an edge of Pad001.
import FreeCAD as App, Part, Sketcher, tempfile, os
doc = App.newDocument("s")
body = doc.addObject("PartDesign::Body", "Body")
def rect_sketch(name, support, sub, w, h):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = (support, [sub]); sk.MapMode = "FlatFace"
    pts = [App.Vector(0, 0, 0), App.Vector(w, 0, 0), App.Vector(w, h, 0), App.Vector(0, h, 0)]
    for i in range(4):
        sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
    return sk
sk = rect_sketch("Sketch", doc.getObject("XY_Plane"), "", 20, 20)
doc.recompute()
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 5; doc.recompute()
top = [i for i, f in enumerate(pad.Shape.Faces, 1) if abs(f.CenterOfMass.z - 5) < 1e-6][0]
sk1 = rect_sketch("Sketch001", pad, "Face%d" % top, 10, 10); doc.recompute()
pad1 = body.newObject("PartDesign::Pad", "Pad001"); pad1.Profile = sk1; pad1.Length = 5; doc.recompute()
top1 = [i for i, f in enumerate(pad1.Shape.Faces, 1) if abs(f.CenterOfMass.z - 10) < 1e-6][0]
sk2 = rect_sketch("Sketch002", pad1, "Face%d" % top1, 3, 3); doc.recompute()
pad2 = body.newObject("PartDesign::Pad", "Pad002"); pad2.Profile = sk2; pad2.Length = 2; doc.recompute()
# extra references: external geometry to a Pad001 edge, and a Chamfer on a Pad001 edge
e_top = [i for i, e in enumerate(pad2.Shape.Edges, 1) if abs(e.CenterOfMass.z - 10) < 1e-6 and e.Length > 9][0]
sk2.addExternal("Pad001", "Edge%d" % e_top); doc.recompute()
ch = body.newObject("PartDesign::Chamfer", "Chamfer"); ch.Base = (pad2, ["Edge%d" % e_top]); ch.Size = 0.5; doc.recompute()
print("chamfer before:", ch.Base, ch.getStatusString())
print("before: Sketch002 support", sk2.AttachmentSupport, "z", sk2.Placement.Base.z)
pad1.Suppressed = True; doc.recompute()
print("suppressed: Sketch002 support", sk2.AttachmentSupport, sk2.getStatusString())
f = os.path.join(tempfile.mkdtemp(), "s.FCStd"); doc.saveAs(f); App.closeDocument(doc.Name)
d = App.openDocument(f)
print("reloaded: Sketch002 support", d.Sketch002.AttachmentSupport)
d.Pad001.Suppressed = False; d.recompute()
sup = d.Sketch002.AttachmentSupport
print("unsuppressed: Sketch002 support", sup, d.Sketch002.getStatusString(), "z", d.Sketch002.Placement.Base.z)
print("unsuppressed: external", d.Sketch002.ExternalGeometry, "chamfer", d.Chamfer.Base, d.Chamfer.getStatusString())
ext_ok = any(o.Name == "Pad001" and not any(x.startswith("?") for x in subs) for o, subs in d.Sketch002.ExternalGeometry)
ch_ok = "Invalid" not in d.Chamfer.State and not any(x.startswith("?") for x in d.Chamfer.Base[1])
print("ext ok", ext_ok, "chamfer ok", ch_ok)
ok = ext_ok and ch_ok and sup and sup[0][0].Name == "Pad001" and abs(d.Sketch002.Placement.Base.z - 10) < 1e-6
if not ok:
    print("REPRODUCED: reference to the suppressed feature lost after reload")
else:
    print("NOT_REPRODUCED: Sketch002 is back on Pad001's top face after reload + unsuppress")
