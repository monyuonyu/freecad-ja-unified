# Issue 29458 (PR 34327): a SubShapeBinder of a sketch outside the Part/Body makes its face on the side picked by the
# face maker, so a Pad of the binder goes the opposite way from a Pad of the sketch for some sketch orientations.
# Checks: for several sketch orientations (XZ like the report, tilted ones), Pad of a new binder vs the sketch normal.
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("t")
part = doc.addObject("App::Part", "Part")
body = doc.addObject("PartDesign::Body", "Body"); part.addObject(body)
grp = doc.addObject("App::DocumentObjectGroup", "Group")
rots = [App.Rotation(App.Vector(1, 0, 0), 90), App.Rotation(App.Vector(1, 0, 0), -90), App.Rotation(App.Vector(0, 1, 0), 90),
        App.Rotation(App.Vector(1, 0, 0), 46), App.Rotation(App.Vector(1, 0, 0), 120), App.Rotation(App.Vector(1, 1, 0), 200),
        App.Rotation(30, 60, 20), App.Rotation(-80, 10, 170)]
wrong = []
for i, r in enumerate(rots):
    sk = doc.addObject("Sketcher::SketchObject", "Sk%d" % i); grp.addObject(sk)
    sk.Placement = App.Placement(App.Vector(0, 0, 0), r)
    pts = [App.Vector(0, 0, 0), App.Vector(10, 0, 0), App.Vector(10, 6, 0), App.Vector(3, 9, 0)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        sk.addGeometry(Part.LineSegment(a, b))
    doc.recompute()
    b = body.newObject("PartDesign::SubShapeBinder", "B%d" % i)
    b.Support = [(sk, "")]
    doc.recompute()
    pad = body.newObject("PartDesign::Pad", "P%d" % i); pad.Profile = b; pad.Length = 5
    doc.recompute()
    n = r.multVec(App.Vector(0, 0, 1))
    c = pad.AddSubShape.CenterOfMass if not pad.AddSubShape.isNull() else pad.Shape.CenterOfMass
    face_c = sk.Shape.Wires[0].CenterOfMass
    side = (c - face_c).dot(n)
    print("rot %d: binder _Version=%s Relative=%s pad valid=%s, pad goes %s the sketch normal (%.2f)" % (
        i, getattr(b, "_Version", "?"), b.Relative, pad.isValid(), "along" if side > 0 else "against", side))
    if side < 0:
        wrong.append(i)
    body.removeObject(pad); doc.removeObject(pad.Name)
    doc.recompute()
if wrong:
    print("REPRODUCED: pad of the binder goes against the sketch normal for orientations", wrong)
else:
    print("NOT_REPRODUCED: pad of a new binder follows the sketch normal for all orientations")
