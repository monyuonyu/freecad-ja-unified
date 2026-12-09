# Issue 15320: PartDesign Revolution "UpToFace" with a datum plane (and an origin plane) as the
# limit was ignored (the Angle value was used instead). Revolve a rectangle about the body Z axis
# up to a datum plane rotated 60 deg (on top of a base box: up-to-face goes through BRepFeat), and check the revolved volume matches 60 deg, not Angle=360.
import FreeCAD, Part, Sketcher, math, os
from FreeCAD import Vector as V
doc = FreeCAD.newDocument("r")
body = doc.addObject("PartDesign::Body", "Body")
xz = [f for f in body.Origin.OriginFeatures if f.Role == "XZ_Plane"][0]
box = body.newObject("PartDesign::AdditiveBox", "Base")
box.Length = 60; box.Width = 60; box.Height = 5
box.Placement = FreeCAD.Placement(V(-30, -30, -5), FreeCAD.Rotation())
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = [(xz, "")]; sk.MapMode = "FlatFace"
pts = [V(10, 0, 0), V(20, 0, 0), V(20, 10, 0), V(10, 10, 0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
dp = body.newObject("PartDesign::Plane", "DatumPlane")
dp.AttachmentSupport = [(xz, "")]; dp.MapMode = "FlatFace"
dp.AttachmentOffset = FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(0, 1, 0), 60))
doc.recompute()
rev = body.newObject("PartDesign::Revolution", "Revolution")
rev.Profile = sk
rev.ReferenceAxis = (sk, ["V_Axis"])
rev.Angle = 360
rev.Type = "UpToFace"
yz = [f for f in body.Origin.OriginFeatures if f.Role == "YZ_Plane"][0]
rev.UpToFace = (yz, [""]) if os.environ.get("M") == "yz" else (dp, [""])
doc.recompute()
full = math.pi * (20**2 - 10**2) * 10
vol = (rev.Shape.Volume - box.Shape.Volume) if not rev.Shape.isNull() else 0
print("state", rev.State, "volume", round(vol, 1), "full", round(full, 1), "ratio", round(vol / full, 3))
want = 0.25 if os.environ.get("M") == "yz" else 60.0 / 360
if vol > 0 and abs(vol / full - want) < 0.005:
    print("NOT_REPRODUCED: revolution stops at the plane (ratio %.3f of a full turn, expected %.3f)" % (vol / full, want))
else:
    print("REPRODUCED: UpToFace plane ignored or wrong angle (expected ratio %.3f)" % want)
