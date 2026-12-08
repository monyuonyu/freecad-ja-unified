# Issue 29926: PartDesign Chamfer "Distance and Angle" on a whole face: the angle is measured from a different
# reference face on some edges (top, then bottom face of a 100 mm cube). Checks that the remaining flat face is a square.
import FreeCAD as App, Part, Sketcher
V = App.Vector
doc = App.newDocument("C")
b = doc.addObject("PartDesign::Body", "Body")
xy = [f for f in b.Origin.OriginFeatures if f.Role == "XY_Plane"][0]
sk = b.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = [(xy, "")]
sk.MapMode = "FlatFace"
p = [V(0, 0, 0), V(100, 0, 0), V(100, 100, 0), V(0, 100, 0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]))
pad = b.newObject("PartDesign::Pad", "Pad")
pad.Profile = sk
pad.Length = 100
doc.recompute()
def face_at(shape, z):
    for i, f in enumerate(shape.Faces):
        bb = f.BoundBox
        if abs(bb.ZMin - z) < 1e-6 and abs(bb.ZMax - z) < 1e-6:
            return "Face%d" % (i + 1), f
bad = []
prev = pad
for z, name in ((100, "Top"), (0, "Bottom")):
    fname, _ = face_at(prev.Shape, z)
    ch = b.newObject("PartDesign::Chamfer", "Chamfer" + name)
    ch.Base = (prev, [fname])
    ch.ChamferType = "Distance and Angle"
    ch.Size = 10
    ch.Angle = 20
    doc.recompute()
    _, f = face_at(ch.Shape, z)
    bb = f.BoundBox
    print(name, "chamfer valid", ch.Shape.isValid(), "flat face X %.3f..%.3f Y %.3f..%.3f" % (bb.XMin, bb.XMax, bb.YMin, bb.YMax))
    insets = [round(bb.XMin, 3), round(100 - bb.XMax, 3), round(bb.YMin, 3), round(100 - bb.YMax, 3)]
    if max(insets) - min(insets) > 1e-3:
        bad.append((name, insets))
    prev = ch
print("REPRODUCED %r" % bad if bad else "NOT_REPRODUCED")
