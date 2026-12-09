# Issue 23154: Pad of PostSketch (4 circles) with Type "UpToShape" (no shape selected -> base
# shape) and Reversed only builds one of the four posts.
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/23154/x_C1CamMount-v1.FCStd/C1CamMount-v1.FCStd")
b = d.Body001; s = d.Sketch012
b.Tip = b.Group[-1] if b.Group[-1].isDerivedFrom("PartDesign::Feature") else b.Tip
feats = [o for o in b.Group if o.isDerivedFrom("PartDesign::Feature") and o.TypeId != "PartDesign::Body"]
b.Tip = [o for o in b.Group if o.isDerivedFrom("PartDesign::FeatureAddSub") or o.isDerivedFrom("PartDesign::Thickness")][-1]
base = b.Tip
p = b.newObject("PartDesign::Pad", "PostPad")
p.Profile = s; p.Type = "UpToShape"; p.Reversed = True
d.recompute()
print("base:", base.Name, "Pad status:", p.getStatusString(), "valid:", p.isValid())
circles = [g for g in s.Geometry if type(g).__name__ == "Circle"]
shp = p.Shape; bshp = base.Shape
grown = 0
for c in circles:
    ctr = s.Placement.multVec(c.Center)
    # find along the normal where the post would be: test points a bit off the sketch plane, both sides
    hits = []
    for dz in (0.5, 1, 2, 3, 5, 8):
        for sg in (1, -1):
            pt = ctr + App.Vector(0, 0, sg * dz)
            if shp.isInside(pt, 1e-6, True) and not bshp.isInside(pt, 1e-6, True):
                hits.append(sg * dz)
    print("circle at (%.2f, %.2f): new material at z offsets %s" % (ctr.x, ctr.y, hits))
    grown += bool(hits)
print("posts built: %d of %d, added volume %.2f" % (grown, len(circles), shp.Volume - bshp.Volume))
if not p.isValid():
    print("REPRODUCED?: Pad fails outright (%s)" % p.getStatusString())
elif grown < len(circles):
    print("REPRODUCED: only %d of %d posts created" % (grown, len(circles)))
else:
    print("NOT_REPRODUCED: all posts created")
