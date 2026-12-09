# Issue 18871: a Pad of a sketch that contains the same circle twice (here the outer or the inner circle of a ring
# is duplicated, as in the attached volume_debug.FCStd) gives a wrong solid with no error: the volume is the full
# outer cylinder plus the ring, or a negative volume. Checks the volume, validity and error state of the Pad.
import FreeCAD as App, Part, Sketcher, math
doc = App.newDocument("i18871")
expect = math.pi * (5.0**2 - 4.5**2) * 1000.0
bad = []
for name, radii in (("outer_twice", (5.0, 5.0, 4.5)), ("inner_twice", (4.5, 4.5, 5.0)), ("no_duplicate", (5.0, 4.5))):
    body = doc.addObject("PartDesign::Body", "Body_" + name)
    sk = body.newObject("Sketcher::SketchObject", "Sketch_" + name)
    sk.AttachmentSupport = (doc.getObject(body.Origin.OriginFeatures[3].Name), [""])  # XY plane
    sk.MapMode = "FlatFace"
    for r in radii:
        sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), r), False)
    pad = body.newObject("PartDesign::Pad", "Pad_" + name)
    pad.Profile = sk
    pad.Length = 1000
    doc.recompute()
    s = body.Shape
    vol = s.Volume if not s.isNull() else float("nan")
    print(name, "wires", [len(w.Edges) for w in sk.Shape.Wires], "padState", pad.State, "valid", s.isValid(),
          "volume", round(vol, 1), "expected", round(expect, 1))
    if "Invalid" not in pad.State and (not s.isValid() or abs(vol - expect) > 1.0):
        bad.append(name)
if bad:
    print("REPRODUCED (Pad silently gives a wrong or invalid solid for:", ", ".join(bad) + ")")
else:
    print("NOT_REPRODUCED (Pad either fails with an error or gives the right ring)")
