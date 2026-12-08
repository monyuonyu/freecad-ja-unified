# Issue 30373: a Pad "Up to face" whose face is the XY plane of a local coordinate system (LCS) with a Z
# offset fails with "Up to face: Must not intersect sketch" on recompute. Open the reporter's file, show
# how UpToFace is stored, touch everything, recompute, and check the Pad.
import FreeCAD, os
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "30373", "pad-bug.FCStd"))
pads = [o for o in doc.Objects if o.TypeId == "PartDesign::Pad"]
for p in pads:
    print(p.Name, "Type", p.Type, "UpToFace", p.UpToFace, "UpToShape", getattr(p, "UpToShape", None))
for o in doc.Objects:
    o.touch()
doc.recompute()
bad = []
for p in pads:
    s = p.Shape
    print(p.Name, "state", p.State, "valid", (not s.isNull()) and s.isValid(), "zmax", None if s.isNull() else round(s.BoundBox.ZMax, 3))
    if "Invalid" in p.State or s.isNull():
        bad.append(p.Name)
print("REPRODUCED (%s)" % bad if bad else "NOT_REPRODUCED")
