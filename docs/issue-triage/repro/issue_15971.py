# Issue 15971: first Pad of a Body whose sketch is attached to a face of another Body imports that Body's feature
import FreeCAD as App, Part
doc = App.newDocument("T")
sb = doc.addObject("PartDesign::Body", "SourceBody")
box = sb.newObject("PartDesign::AdditiveBox", "SourceBox"); box.Length = 10; box.Width = 10; box.Height = 2
doc.recompute()
top = ["Face%d" % (i + 1) for i, f in enumerate(box.Shape.Faces) if abs(f.CenterOfMass.z - 2) < 1e-7][0]
tb = doc.addObject("PartDesign::Body", "TargetBody"); tb.Placement.Base = App.Vector(0, 0, 20)
sk = tb.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = (box, [top]); sk.MapMode = "FlatFace"
pts = [App.Vector(1, 1, 0), App.Vector(3, 1, 0), App.Vector(3, 4, 0), App.Vector(1, 4, 0)]
for i in range(4): sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
pad = tb.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 4
doc.recompute()
print("pad state", pad.State, "solids", len(pad.Shape.Solids), "volume", pad.Shape.Volume, "expected", 24, "BaseFeature", pad.BaseFeature, flush=True)
if "Invalid" in pad.State or abs(pad.Shape.Volume - 24) > 1e-6:
    print("REPRODUCED: pad imports the other body's feature (volume %.3f, state %s)" % (pad.Shape.Volume, pad.State))
else:
    print("NOT_REPRODUCED")
