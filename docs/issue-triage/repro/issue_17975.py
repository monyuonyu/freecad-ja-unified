# Issue 17975: Datum plane / sketch attached to a box face with InertialCS map mode errors
# ("inertia tensor has axis of symmetry") and the datum plane is not centred.
import FreeCAD
doc = FreeCAD.newDocument("t")
results = []
for L, W in ((10, 10), (20, 10)):
    body = doc.addObject("PartDesign::Body", "Body")
    box = body.newObject("PartDesign::AdditiveBox", "Box"); box.Length = L; box.Width = W; box.Height = 5
    doc.recompute()
    # top face (z = 5)
    top = [i for i, f in enumerate(box.Shape.Faces) if abs(f.CenterOfMass.z - 5) < 1e-6][0] + 1
    for kind in ("PartDesign::Plane", "Sketcher::SketchObject"):
        o = body.newObject(kind, "Att")
        o.AttachmentSupport = [(box, "Face%d" % top)]
        o.MapMode = "InertialCS"
        doc.recompute()
        pos = o.Placement.Base
        exp = box.Shape.Faces[top - 1].CenterOfMass
        ok = o.isValid() and (pos - exp).Length < 1e-6
        print("%dx%d %s: valid=%s status=%s pos=%s expected=%s" % (L, W, kind, o.isValid(), o.getStatusString(), pos, exp))
        results.append(((L, W, kind), ok))
bad = [k for k, ok in results if not ok]
if bad:
    print("REPRODUCED: InertialCS failed or off-centre for", bad)
else:
    print("NOT_REPRODUCED")
