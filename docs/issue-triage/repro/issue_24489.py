# Issue 24489: PartDesign Revolution whose profile is a face of the previous feature (axis = an edge
# of that face) gives a corrupt result, and toggling Body.AllowCompound (full recompute) fixes it.
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("r")
body = doc.addObject("PartDesign::Body", "Body")
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = (doc.getObject("XY_Plane"), [""]); sk.MapMode = "FlatFace"
pts = [App.Vector(0, 0, 0), App.Vector(10, 0, 0), App.Vector(10, 10, 0), App.Vector(0, 10, 0)]
for i in range(4): sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
doc.recompute()
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 10; doc.recompute()
padvol = pad.Shape.Volume
# side face x=10, axis = its top edge (x=10, z=10, along Y)
fi = [i for i, f in enumerate(pad.Shape.Faces, 1) if abs(f.CenterOfMass.x - 10) < 1e-6][0]
ei = [i for i, e in enumerate(pad.Shape.Edges, 1)
      if abs(e.CenterOfMass.x - 10) < 1e-6 and abs(e.CenterOfMass.z - 10) < 1e-6][0]
rev = body.newObject("PartDesign::Revolution", "Revolution")
rev.Profile = (pad, ["Face%d" % fi])
rev.ReferenceAxis = (pad, ["Edge%d" % ei])
rev.Angle = 90
doc.recompute()
a = rev.AddSubShape
print("tool vol %.3f bbox %s" % (a.Volume, a.BoundBox))
if a.BoundBox.XMax < 10 + 1e-6:  # swept into the box: flip so it adds material
    rev.Reversed = True; doc.recompute(); a = rev.AddSubShape
    print("reversed: tool vol %.3f bbox %s" % (a.Volume, a.BoundBox))
def info(tag):
    s = rev.Shape
    print("[%s] rev status %s, solids %d, valid %s, vol %.3f | pad valid %s vol %.3f" % (
        tag, rev.getStatusString(), len(s.Solids), s.isValid(), s.Volume, pad.Shape.isValid(), pad.Shape.Volume))
    return s.isValid(), len(s.Solids), round(s.Volume, 3)
first = info("first recompute")
body.AllowCompound = not body.AllowCompound; doc.recompute()
second = info("after toggling AllowCompound")
expected = padvol + 3.141592653589793 * 10 * 10 / 4 * 10  # quarter cylinder r=10, h=10 added
print("expected volume approx %.3f" % expected)
if first != second or not first[0] or abs(first[2] - expected) > 1e-3:
    print("REPRODUCED: revolution result wrong on first compute (differs after full recompute)")
else:
    print("NOT_REPRODUCED: revolution correct on first compute")
