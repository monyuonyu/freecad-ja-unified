# Issue 25050: PartDesign Thickness with value >= pad height produces an invalid shape silently.
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("t")
body = doc.addObject("PartDesign::Body", "Body")
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = (doc.getObject("XY_Plane"), [""]); sk.MapMode = "FlatFace"
sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 20))
doc.recompute()
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 10
doc.recompute()
top = [i for i, f in enumerate(pad.Shape.Faces, 1) if abs(f.CenterOfMass.z - 10) < 1e-6 and f.Surface.TypeId == "Part::GeomPlane"][0]
th = body.newObject("PartDesign::Thickness", "Thickness")
th.Base = (pad, ["Face%d" % top])
silent_bad = []
for v in (5, 9.9, 10, 12):
    th.Value = v
    doc.recompute()
    s = th.Shape
    err = "Invalid" in th.State
    valid = (not s.isNull()) and s.isValid()
    print("Value %5.1f: error flagged=%s msg=%r  shape null=%s valid=%s vol=%s" % (
        v, err, th.getStatusString(), s.isNull(), valid, None if s.isNull() else round(s.Volume, 2)))
    if not err and not valid:
        silent_bad.append(v)
if silent_bad:
    print("REPRODUCED: invalid shape without an error for values", silent_bad)
else:
    print("NOT_REPRODUCED: every bad value is reported as an error (or the shape is valid)")
