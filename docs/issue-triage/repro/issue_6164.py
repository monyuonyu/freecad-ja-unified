# Issue 6164: PartDesign Boolean Cut in a Body with a moved Placement, base = Revolution of an XZ sketch,
# tool = another Body: the Boolean result comes out rotated/moved instead of matching the Revolution.
import FreeCAD as App, Part, Sketcher
V = App.Vector
doc = App.newDocument("B")
def plane(body, role):
    for f in body.Origin.OriginFeatures:
        if f.Role == role:
            return f
b1 = doc.addObject("PartDesign::Body", "Body")
b1.Placement.Base = V(50, 0, 0)
sk = b1.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = [(plane(b1, "XZ_Plane"), "")]
sk.MapMode = "FlatFace"
pts = [V(10, 10, 0), V(20, 10, 0), V(20, 20, 0), V(10, 20, 0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
for i in range(4):
    sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1))
rev = b1.newObject("PartDesign::Revolution", "Revolution")
rev.Profile = sk
rev.ReferenceAxis = (sk, ["V_Axis"])
rev.Angle = 360
doc.recompute()
b2 = doc.addObject("PartDesign::Body", "Body001")
sk2 = b2.newObject("Sketcher::SketchObject", "Sketch001")
sk2.AttachmentSupport = [(plane(b2, "XY_Plane"), "")]
sk2.MapMode = "FlatFace"
sk2.addGeometry(Part.Circle(V(65, 15, 0), V(0, 0, 1), 5))
pad = b2.newObject("PartDesign::Pad", "Pad")
pad.Profile = sk2
pad.Length = 30
doc.recompute()
bo = b1.newObject("PartDesign::Boolean", "Boolean")
bo.Type = "Cut"
bo.addObjects([b2])
doc.recompute()
rb = rev.Shape.BoundBox
bb = bo.Shape.BoundBox
print("Revolution global bbox", rb)
print("Boolean global bbox   ", bb)
print("Body bbox", b1.Shape.BoundBox, "valid", bo.Shape.isValid(), "vol rev %.2f bool %.2f" % (rev.Shape.Volume, bo.Shape.Volume))
same = all(abs(a - b) < 1e-3 for a, b in zip((rb.XMin, rb.XMax, rb.YMin, rb.YMax, rb.ZMin, rb.ZMax), (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)))
cut = bo.Shape.Volume < rev.Shape.Volume - 1e-3
print("REPRODUCED (boolean result not in place of the revolution or nothing cut)" if not (same and cut) else "NOT_REPRODUCED")
