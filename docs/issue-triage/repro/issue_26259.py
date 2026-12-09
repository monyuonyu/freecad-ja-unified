# Issue 26259: padding Sketch007 (an arc that follows an external projection of another arc)
# gives "multiple solids" / null shape / access violation.
import os
import FreeCAD as App, Part
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b21_26259/faulty project file.FCStd")
for o in d.Objects: o.touch()
d.recompute()
print("errors after reload:", [(o.Name, o.getStatusString()) for o in d.Objects if "Invalid" in o.State or "Error" in o.State])
body = d.getObject("Body"); sk = d.getObject("Sketch007")
print("Sketch007 support:", sk.AttachmentSupport, "geo:", [g.TypeId for g in sk.Geometry], "ext:", sk.ExternalGeometry)
print("Sketch007 shape: wires", len(sk.Shape.Wires), "closed", [w.isClosed() for w in sk.Shape.Wires])
print("Tip before:", body.Tip.Name, "solids", len(body.Shape.Solids), "valid", body.Shape.isValid())
pad = body.newObject("PartDesign::Pad", "PadX")
pad.Profile = sk
pad.Length = 5
d.recompute()
print("PadX status:", pad.State, pad.getStatusString())
s = pad.Shape
print("PadX: null", s.isNull(), "solids", 0 if s.isNull() else len(s.Solids), "valid", (not s.isNull()) and s.isValid())
pad.Reversed = True; d.recompute()
s2 = pad.Shape
print("PadX reversed:", pad.getStatusString(), "solids", 0 if s2.isNull() else len(s2.Solids))
bad = ("Invalid" in pad.State) or s.isNull() or len(s.Solids) != 1
if bad:
    print("REPRODUCED: pad of Sketch007 fails or gives more than one solid")
else:
    print("NOT_REPRODUCED: pad of Sketch007 gives one valid solid (no crash)")
pad.Reversed = False; d.recompute()
add = pad.AddSubShape; base = body.getObject("Fillet003").Shape if False else d.getObject("Fillet003").Shape
dist = add.distToShape(base)[0]
print("pad tool vs body: distance %.3g, common volume %.6g" % (dist, add.common(base).Volume))
fz = base.fuse(add); print("plain fuse solids:", len(fz.Solids))
fz2 = base.fuse([add], 1e-5); print("fuzzy (1e-5) fuse solids:", len(fz2.Solids))
