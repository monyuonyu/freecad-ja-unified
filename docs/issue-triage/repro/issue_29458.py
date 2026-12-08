# Issue 29458: a SubShapeBinder of a sketch that sits in a group outside the Part, padded inside a Body,
# goes the other way than a Pad of the same sketch. Build the steps of the issue from scratch (sketch on
# the XZ plane, moved to a group outside the Part), pad the binder and a copy of the sketch inside the
# body, and compare the side (sign of Y) each Pad goes to. Also reopen the reporter's file if present.
import FreeCAD, os, Part, Sketcher
from FreeCAD import Vector as V
doc = FreeCAD.newDocument("b")
part = doc.addObject("App::Part", "Part")
body = doc.addObject("PartDesign::Body", "Body")
part.addObject(body)
xz = [f for f in body.Origin.OriginFeatures if f.Role == "XZ_Plane"][0]
def rect_sketch(name):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(xz, "")]
    sk.MapMode = "FlatFace"
    pts = [V(0, 0, 0), V(10, 0, 0), V(10, 5, 0), V(0, 5, 0)]
    for i in range(4):
        sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
    for i in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1))
    return sk
ref = rect_sketch("RefSketch")
padref = body.newObject("PartDesign::Pad", "PadRef")
padref.Profile = ref
padref.Length = 3
doc.recompute()
moved = rect_sketch("MovedSketch")
doc.recompute()
grp = doc.addObject("App::DocumentObjectGroup", "Group")
body.removeObject(moved)
grp.addObject(moved)
doc.recompute()
binder = body.newObject("PartDesign::SubShapeBinder", "Binder")
binder.Support = [(moved, "")]
padb = body.newObject("PartDesign::Pad", "PadBinder")
padb.Profile = binder
padb.Length = 3
doc.recompute()
print("binder _Version", binder._Version if hasattr(binder, "_Version") else "?")
print("moved sketch placement", moved.Placement, "in body:", body.hasObject(moved))
for p in (padref, padb):
    print(p.Name, "state", p.State, "AddSubShape Y range", round(p.AddSubShape.BoundBox.YMin, 3), round(p.AddSubShape.BoundBox.YMax, 3))
sref = 1 if padref.AddSubShape.BoundBox.YMax > 1e-6 else -1
sb = 1 if padb.AddSubShape.BoundBox.YMax > 1e-6 else -1
print("REPRODUCED (binder pad goes the other way)" if sref != sb else "NOT_REPRODUCED (both pads go the same way)")
f = os.path.join(os.environ.get("TRIAGE_DL", ""), "29458", "subshapebinder_wrong_orientation.FCStd")
if os.path.exists(f):
    d2 = FreeCAD.openDocument(f)
    for o in d2.Objects:
        if o.TypeId == "PartDesign::SubShapeBinder":
            print("reporter file binder", o.Name, "_Version", o._Version)
