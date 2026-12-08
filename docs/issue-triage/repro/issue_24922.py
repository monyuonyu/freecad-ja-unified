# Issue 24922: Body = Pad, Pocket, Mirrored(of Pocket), Pad001. Set Tip=Pad, delete Pocket,
# create a new feature: it should be inserted right after the Tip (Pad), before Mirrored.
import FreeCAD as App, Part
d = App.newDocument("t")
b = d.addObject("PartDesign::Body", "Body")
def sketch(name, pts, plane=3):
    s = b.newObject("Sketcher::SketchObject", name)
    s.AttachmentSupport = [(b.Origin.OriginFeatures[plane], "")]; s.MapMode = "FlatFace"
    for i in range(len(pts)): s.addGeometry(Part.LineSegment(App.Vector(*pts[i]), App.Vector(*pts[(i+1) % len(pts)])))
    return s
s0 = sketch("Sketch", [(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)])
pad = b.newObject("PartDesign::Pad", "Pad"); pad.Profile = s0; pad.Length = 10
s1 = sketch("Sketch001", [(5,5,0),(10,5,0),(10,10,0),(5,10,0)])
pocket = b.newObject("PartDesign::Pocket", "Pocket"); pocket.Profile = s1; pocket.Type = "ThroughAll"; pocket.Reversed = True
d.recompute()
mir = b.newObject("PartDesign::Mirrored", "Mirrored"); mir.Originals = [pocket]
mir.MirrorPlane = (b.Origin.OriginFeatures[4], [""])
d.recompute()
s2 = sketch("Sketch002", [(-5,-5,0),(5,-5,0),(5,5,0),(-5,5,0)])
pad1 = b.newObject("PartDesign::Pad", "Pad001"); pad1.Profile = s2; pad1.Length = 20
d.recompute()
feats = lambda: [o.Name for o in b.Group if o.isDerivedFrom("PartDesign::Feature") and not o.Name.startswith("Sketch")]
print("initial:", feats(), "Mirrored.BaseFeature =", mir.BaseFeature.Name)
b.Tip = pad
# delete Pocket the way the GUI does: PartDesignGui::ViewProvider::onDelete calls
# body.removeObject(feature) (relinks BaseFeature), then Std_Delete removes it from the document
b.removeObject(pocket)
d.removeObject("Pocket")
d.recompute()
print("after delete: ", feats(), "Mirrored.BaseFeature =", mir.BaseFeature and mir.BaseFeature.Name, "Tip =", b.Tip.Name)
# create a new feature at the Tip, as the GUI command does (body.newObject inserts after Tip)
newpad = b.newObject("PartDesign::Pad", "Pad002"); newpad.Profile = s1; newpad.Length = 3
d.recompute()
order = feats()
print("after new feature:", order, "Mirrored.BaseFeature =", mir.BaseFeature and mir.BaseFeature.Name, "Pad002.BaseFeature =", newpad.BaseFeature and newpad.BaseFeature.Name)
if order.index("Pad002") == order.index("Pad") + 1:
    print("NOT_REPRODUCED: new feature placed right after the Tip")
else:
    print("REPRODUCED: new feature not placed right after the Tip")
