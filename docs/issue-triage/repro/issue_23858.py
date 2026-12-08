# Issue 23858: tapered hole (taper 50 deg) fails with "Could not revolve sketch"
# when the cone closes before the depth; the task panel preview fails silently.
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("t")
body = doc.addObject("PartDesign::Body", "Body")
sk = body.newObject("Sketcher::SketchObject", "S"); sk.AttachmentSupport = [(doc.getObject("XY_Plane") or body.Origin.OriginFeatures[3], "")]
sk.MapMode = "FlatFace"
pts = [App.Vector(-20,-20,0), App.Vector(20,-20,0), App.Vector(20,20,0), App.Vector(-20,20,0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(pts[i], pts[(i+1)%4]))
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 5
sk2 = body.newObject("Sketcher::SketchObject", "S2"); sk2.AttachmentSupport = [(pad, "Face6")]; sk2.MapMode = "FlatFace"
sk2.addGeometry(Part.Circle(App.Vector(0,0,0), App.Vector(0,0,1), 5))
doc.recompute()
hole = body.newObject("PartDesign::Hole", "Hole"); hole.Profile = sk2
hole.Diameter = 10; hole.Tapered = True; hole.TaperedAngle = 50
res = {}
for depth in (5, 7):
    hole.Depth = depth
    doc.recompute()
    res[depth] = hole.State
    print("depth", depth, "state", hole.State, "valid", hole.Shape.isValid() if not hole.Shape.isNull() else None)
if "Invalid" in res[7] and "Invalid" not in res[5]:
    print("REPRODUCED: depth 7 fails (cone apex above full depth), depth 5 works")
else:
    print("NOT_REPRODUCED")
