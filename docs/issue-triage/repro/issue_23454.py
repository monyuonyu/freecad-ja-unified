# Issue 23454: changing a Pad's TaperAngle breaks a SubShapeBinder that references it.
# No file was attached; guess: binder in another Body bound to the Pad's side / top faces.
import FreeCAD as App, Part
d = App.newDocument("t")
b = d.addObject("PartDesign::Body", "Body")
s = b.newObject("Sketcher::SketchObject", "Sketch")
s.AttachmentSupport = [(b.Origin.OriginFeatures[3], "")]; s.MapMode = "FlatFace"
pts = [App.Vector(0,0,0), App.Vector(20,0,0), App.Vector(20,10,0), App.Vector(0,10,0)]
for i in range(4): s.addGeometry(Part.LineSegment(pts[i], pts[(i+1) % 4]))
pad = b.newObject("PartDesign::Pad", "Pad"); pad.Profile = s; pad.Length = 10
d.recompute()
top = [i+1 for i, f in enumerate(pad.Shape.Faces) if abs(f.CenterOfMass.z - 10) < 1e-6][0]
side = [i+1 for i, f in enumerate(pad.Shape.Faces) if abs(f.CenterOfMass.y) < 1e-6][0]
b2 = d.addObject("PartDesign::Body", "Body001")
results = {}; want = {}
for label, sub in (("whole body", ""), ("top face", "Face%d" % top), ("side face", "Face%d" % side)):
    bd = b2.newObject("PartDesign::SubShapeBinder", "Binder")
    bd.Support = [(b, ("Pad.%s" % sub,) if sub else ("",))]
    results[label] = bd; want[label] = 6 if not sub else 1
d.recompute()
for k, bd in results.items(): print("before:", k, bd.Name, bd.isValid(), "faces", len(bd.Shape.Faces))
bad = []
for ang in (5, 10, -5):
    pad.TaperAngle = ang; d.recompute()
    for k, bd in results.items():
        ok = bd.isValid() and not bd.Shape.isNull() and len(bd.Shape.Faces) == want[k]
        if not ok: bad.append((ang, k, bd.getStatusString()))
    print("taper %g:" % ang, [(k, bd.isValid(), len(bd.Shape.Faces)) for k, bd in results.items()], "pad", pad.getStatusString())
for k, bd in results.items(): print("support after:", k, bd.Support)
if bad: print("REPRODUCED: face binders lose their face and bind the whole Pad:", bad)
else: print("NOT_REPRODUCED: binders survive taper changes (guessed setup; the reporter's exact references are unknown)")
