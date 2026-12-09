# Issue 18236: PartDesign AdditivePipe along a curved spine crossing a padded hexagon
# fails with "Tool shape is not valid for boolean operation".
import os
import FreeCAD
p = os.environ.get("TRIAGE_PILOT", ".") + "/dl/b42/18236/2L-curves.FCStd"
doc = FreeCAD.openDocument(p)
doc.recompute()
for s in ("Sketch", "Sketch001", "Sketch002"):
    o = doc.getObject(s)
    print(s, o.AttachmentSupport, o.MapMode, [g.__class__.__name__ for g in o.Geometry], "closed wires:", [w.isClosed() for w in o.Shape.Wires])
print("Pad base:", doc.Pad.Profile)
body = doc.Body
res = []
used = doc.Pad.Profile[0].Name
cands = [s for s in ("Sketch", "Sketch001", "Sketch002") if s != used]
for prof in cands:
    for spine in cands:
        if prof == spine: continue
        pr = doc.getObject(prof); sp = doc.getObject(spine)
        if not all(w.isClosed() for w in pr.Shape.Wires) or not pr.Shape.Wires: continue
        pipe = body.newObject("PartDesign::AdditivePipe", "Pipe")
        pipe.Profile = pr
        arcs = ["Edge%d" % (i+1) for i, e in enumerate(sp.Shape.Edges) if e.Curve.TypeId == "Part::GeomCircle" and not e.isClosed()]
        print("spine edges", arcs)
        pipe.Spine = (sp, arcs)
        doc.recompute()
        st = pipe.getStatusString()
        print("pad+pipe volume check: body", body.Shape.Volume, "pad", doc.Pad.Shape.Volume); print("profile", prof, "spine", spine, "valid", pipe.isValid(), st, "vol", pipe.Shape.Volume if pipe.Shape.isValid() and not pipe.Shape.isNull() else None)
        res.append((pipe.isValid(), st))
        body.removeObject(pipe); doc.removeObject(pipe.Name); doc.recompute()
if any("Tool shape is not valid" in s for v, s in res):
    print("REPRODUCED:", res)
elif res and all(v for v, s in res):
    print("NOT_REPRODUCED: pipe builds fine", res)
else:
    print("UNCLEAR", res)
