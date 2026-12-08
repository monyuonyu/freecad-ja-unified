# Issue 9527: moving a Pad (and its sketch) from Body001 to Body with Body.removeObjects/addObjects
# (what PartDesign_MoveFeature does) leaves Body001.Tip pointing at the moved Pad
import FreeCAD, Part, Sketcher
V = FreeCAD.Vector
doc = FreeCAD.newDocument("t")
b1 = doc.addObject("PartDesign::Body", "Body")
b2 = doc.addObject("PartDesign::Body", "Body001")
sk = doc.addObject("Sketcher::SketchObject", "Sketch"); b2.addObject(sk)
pts = [V(0, 0, 0), V(10, 0, 0), V(10, 10, 0), V(0, 10, 0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
pad = doc.addObject("PartDesign::Pad", "Pad"); b2.addObject(pad)
pad.Profile = sk; pad.Length = 5
doc.recompute()
print("before: Body001.Tip", b2.Tip.Name if b2.Tip else None)
b2.removeObjects([sk, pad])
b1.addObjects([sk, pad])
doc.recompute()
print("after: Body.Tip", b1.Tip.Name if b1.Tip else None, "Body001.Tip", b2.Tip.Name if b2.Tip else None,
      "Body001.Group", [o.Name for o in b2.Group])
pad.Length = 7
doc.recompute()
print("pad valid", pad.isValid(), pad.getStatusString(), "Body001 valid", b2.isValid(), b2.getStatusString())
bad = b2.Tip == pad
print("REPRODUCED (source body keeps the moved Pad as Tip)" if bad else "NOT_REPRODUCED")
