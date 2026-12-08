# Issue 28712: a PartDesign Pocket with no base shape (first feature of a Body, or after the
# feature before it is deleted) must not turn into an additive feature that outputs the tool.
import FreeCAD as App
import Part, Sketcher

doc = App.newDocument("i28712")
body = doc.addObject("PartDesign::Body", "Body")

def rect(name, w, h):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]  # XY plane
    sk.MapMode = "FlatFace"
    p = [App.Vector(0, 0, 0), App.Vector(w, 0, 0), App.Vector(w, h, 0), App.Vector(0, h, 0)]
    for i in range(4):
        sk.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]))
    return sk

# case 1: pocket as the first solid feature of the body
sk = rect("Sketch", 10, 10)
pocket = body.newObject("PartDesign::Pocket", "Pocket")
pocket.Profile = sk
pocket.Length = 5
doc.recompute()
vol1 = pocket.Shape.Volume if not pocket.Shape.isNull() else 0.0
print("case1 pocket state", pocket.State, "volume", round(vol1, 6))

# case 2 (the report): pad, binder of the pad's sketch, pocket of the binder, then delete the pad
doc2 = App.newDocument("i28712b")
body = doc2.addObject("PartDesign::Body", "Body")
sk2 = rect("Sketch", 20, 20)
pad = body.newObject("PartDesign::Pad", "Pad")
pad.Profile = sk2
pad.Length = 10
doc2.recompute()
binder = body.newObject("PartDesign::SubShapeBinder", "Binder")
binder.Support = [(sk2, ("",))]
binder.Offset = -2
doc2.recompute()
pocket2 = body.newObject("PartDesign::Pocket", "Pocket")
pocket2.Profile = binder
pocket2.Length = 5
pocket2.Reversed = True
doc2.recompute()
print("case2 before delete: pocket volume", round(pocket2.Shape.Volume, 6), "pad", round(pad.Shape.Volume, 6))
body.removeObject(pad)
doc2.removeObject(pad.Name)
pocket2.touch()
doc2.recompute()
vol2 = pocket2.Shape.Volume if not pocket2.Shape.isNull() else 0.0
print("case2 after delete: pocket state", pocket2.State, "volume", round(vol2, 6),
      "AddSubShape volume", round(pocket2.AddSubShape.Volume, 6) if not pocket2.AddSubShape.isNull() else 0)

bad = []
if vol1 > 1e-6:
    bad.append("case1 pocket without base has volume %.3f" % vol1)
if vol2 > 1e-6:
    bad.append("case2 pocket without base has volume %.3f" % vol2)
print(("REPRODUCED " + "; ".join(bad)) if bad else "NOT_REPRODUCED")
