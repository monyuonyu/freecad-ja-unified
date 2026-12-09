# Issue 34522: a SubShapeBinder (MakeFace=True) bound to a sketch with an outline and a hole
# makes two faces (the ring and a second face filling the hole) instead of one face with a hole.
# A Pad of the sketch itself gets the hole. Checks the binder's face count and total area.
import FreeCAD as App, Part
d = App.newDocument("Bind")
b = d.addObject("PartDesign::Body", "Body")
sk = b.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = [(b.Origin.OriginFeatures[3], "")]
sk.MapMode = "FlatFace"
for w in (20, 10):  # 40 x 40 outline with a 20 x 20 hole
    p = [(-w, -w), (w, -w), (w, w), (-w, w)]
    for i in range(4):
        sk.addGeometry(Part.LineSegment(App.Vector(*p[i], 0), App.Vector(*p[(i + 1) % 4], 0)))
pad = b.newObject("PartDesign::Pad", "PadOfSketch")
pad.Profile = sk
pad.Length = 1
d.recompute()
sb = d.addObject("PartDesign::SubShapeBinder", "Binder")
sb.Support = [(sk, ("",))]
sb.MakeFace = True
d.recompute()
areas = [round(f.Area, 1) for f in sb.Shape.Faces]
print("pad volume", round(pad.Shape.Volume, 1), "binder faces", areas, "total", round(sb.Shape.Area, 1))
if abs(sb.Shape.Area - 1200) > 1e-3:
    print("REPRODUCED: the binder covers the hole (area %.1f instead of 1200)" % sb.Shape.Area)
else:
    print("NOT_REPRODUCED: one face with a hole, area 1200")
