# Issue 27113: a SubShapeBinder with Offset on the top ring face of an outward Thickness fails
# ("failed to make 2D offset" / no change). Also checks Part makeOffset2D on a ring face directly.
import FreeCAD as App
import Part, Sketcher

doc = App.newDocument("i27113")
body = doc.addObject("PartDesign::Body", "Body")
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
sk.MapMode = "FlatFace"
p = [App.Vector(0, 0, 0), App.Vector(30, 0, 0), App.Vector(30, 20, 0), App.Vector(0, 20, 0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]))
pad = body.newObject("PartDesign::Pad", "Pad")
pad.Profile = sk
pad.Length = 10
doc.recompute()
top = [i + 1 for i, f in enumerate(pad.Shape.Faces) if abs(f.CenterOfMass.z - 10) < 1e-6][0]
results = {}
for reversed_ in (True, False):  # True = inwards (works per report), False = outwards
    th = body.newObject("PartDesign::Thickness", "Thickness")
    th.Base = (pad, ["Face%d" % top])
    th.Value = 1.5
    th.Reversed = reversed_
    doc.recompute()
    ring = [i + 1 for i, f in enumerate(th.Shape.Faces)
            if len(f.Wires) == 2 and abs(f.CenterOfMass.z - th.Shape.BoundBox.ZMax) < 1e-6]
    b = body.newObject("PartDesign::SubShapeBinder", "Binder")
    b.Support = [(th, ("Face%d" % ring[0],))]
    doc.recompute()
    area0 = b.Shape.Area
    b.Offset = 1.1
    doc.recompute()
    area1 = b.Shape.Area
    face = th.Shape.Faces[ring[0] - 1]
    first_is_outer = face.Wires[0].isSame(face.OuterWire)
    try:
        o = face.makeOffset2D(1.1)
        direct = round(o.Area, 3)
    except Exception as e:
        direct = "error: %s" % e
    results["inwards" if reversed_ else "outwards"] = (b.State, round(area0, 3), round(area1, 3), first_is_outer, direct)
    print("inwards" if reversed_ else "outwards", "binder state", b.State, "area before/after offset",
          round(area0, 3), round(area1, 3), "first wire is outer", first_is_outer, "face.makeOffset2D area", direct)
    body.removeObject(b); doc.removeObject(b.Name)
    body.removeObject(th); doc.removeObject(th.Name)
    doc.recompute()
bad = [k for k, v in results.items() if "Invalid" in v[0] or abs(v[2] - v[1]) < 1e-6 or isinstance(v[4], str)]
print(("REPRODUCED offset fails for %s" % bad) if bad else "NOT_REPRODUCED")
