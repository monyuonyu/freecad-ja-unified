# Issue 34293 (PR 34317): PartDesign Draft with a large angle on a rounded-corner pad; OCCT's BRepOffsetAPI_DraftAngle
# can return an invalid solid and PartDesign::Draft::execute() keeps it without an error.
# Checks: Draft 45 deg on both caps of a rounded-square pad (model from the PR's test); invalid shape without error = REPRODUCED.
import math
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("t")
half, r = 25.0, 4.0
inner = half - r
n = App.Vector(0, 0, 1)
def arc(x, y, s):
    return Part.ArcOfCircle(Part.Circle(App.Vector(x, y, 0), n, r), s, s + math.pi / 2)
body = doc.addObject("PartDesign::Body", "Body")
doc.recompute()
planes = {f.Role: f for f in body.Origin.OriginFeatures if f.Role.endswith("_Plane")}
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = [(planes["XZ_Plane"], "")]; sk.MapMode = "FlatFace"
sk.addGeometry([
    Part.LineSegment(App.Vector(-inner, -half, 0), App.Vector(inner, -half, 0)), arc(inner, -inner, -math.pi / 2),
    Part.LineSegment(App.Vector(half, -inner, 0), App.Vector(half, inner, 0)), arc(inner, inner, 0),
    Part.LineSegment(App.Vector(inner, half, 0), App.Vector(-inner, half, 0)), arc(-inner, inner, math.pi / 2),
    Part.LineSegment(App.Vector(-half, inner, 0), App.Vector(-half, -inner, 0)), arc(-inner, -inner, math.pi)], False)
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 250.0
doc.recompute()
caps = ["Face%d" % (i + 1) for i, f in enumerate(pad.Shape.Faces)
        if f.Surface.TypeId == "Part::GeomPlane" and abs(f.normalAt(0, 0).y) > 0.99]
bad = []
for ang in (10.0, 30.0, 45.0):
    d = body.newObject("PartDesign::Draft", "Draft")
    d.Base = (pad, caps); d.Angle = ang; d.NeutralPlane = (planes["XZ_Plane"], [""])
    doc.recompute()
    err = "Invalid" in d.State
    valid = (not d.Shape.isNull()) and d.Shape.isValid()
    print("angle %4.1f: error=%s msg=%r shape valid=%s" % (ang, err, d.getStatusString(), valid))
    if not err and not valid:
        bad.append(ang)
    doc.removeObject(d.Name); doc.recompute()
if bad:
    print("REPRODUCED: Draft kept an invalid solid without an error at angles", bad)
else:
    print("NOT_REPRODUCED: no invalid Draft result kept silently")
