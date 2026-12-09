# Issue 33983: PartDesign LinearPattern in "Transform tool shapes" mode on a Pad plus a Pocket with
# Operation=Common (the reporter's setup: both selected). The copies should look like the original
# (box ∩ cylinder); the report says they come out as box minus cylinder.
# 10x10x10 box pad, Common pocket with a r=4 circle through it (kept volume pi*16*10 = 502.7).
# Pattern Pad+Pocket twice, offset 20 in X: expected volume 2 x 502.7.
import FreeCAD as App, Part, math
V = App.Vector
d = App.newDocument("C")
b = d.addObject("PartDesign::Body", "Body")
xy = [f for f in b.Origin.OriginFeatures if f.Role == "XY_Plane"][0]
def sketch(name, z=0):
    s = b.newObject("Sketcher::SketchObject", name)
    s.AttachmentSupport = [(xy, "")]; s.MapMode = "FlatFace"
    s.AttachmentOffset = App.Placement(V(0, 0, z), App.Rotation())
    return s
s1 = sketch("S1")
p = [V(0, 0, 0), V(10, 0, 0), V(10, 10, 0), V(0, 10, 0)]
for i in range(4):
    s1.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]))
pad = b.newObject("PartDesign::Pad", "Pad"); pad.Profile = s1; pad.Length = 10
s2 = sketch("S2", 10)
s2.addGeometry(Part.Circle(V(5, 5, 0), V(0, 0, 1), 4))
pk = b.newObject("PartDesign::Pocket", "Pocket"); pk.Profile = s2; pk.Type = "ThroughAll"; pk.Operation = "Common"
d.recompute()
one = pk.Shape.Volume
print("pad", round(pad.Shape.Volume, 1), "pocket(Common)", round(one, 1))
lp = b.newObject("PartDesign::LinearPattern", "LP")
lp.Originals = [pad, pk]; lp.Direction = (s1, ["H_Axis"]); lp.Length = 20; lp.Occurrences = 2
d.recompute()
vol = lp.Shape.Volume if not lp.Shape.isNull() else 0
print("pattern state", lp.State, "volume", round(vol, 1), "expected", round(2 * one, 1),
      "box minus cylinder would give", round(one + (1000 - one), 1))
if abs(vol - 2 * one) > 1e-2:
    print("REPRODUCED: the pattern copy is not the Common of the original (volume %.1f, expected %.1f)" % (vol, 2 * one))
else:
    print("NOT_REPRODUCED: both copies are the Common, volume %.1f" % vol)
