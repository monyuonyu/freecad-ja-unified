# Issue 30828: in the reporter's file a Body is based on a solid made with Mesh -> Shape -> solid, and a
# simple Pad on it fails (reported as a regression after weekly 2026.05.27). Recompute the file and check
# every PartDesign feature and the base solid.
# Note: the file holds no Pad, only the Clone (BaseFeature) of the converted solid; "REPRODUCED" here
# means the Clone is invalid, which on 2026-12-09 came from the converted solid itself being invalid
# (isValid False, 28120 faces): the mesh has holes, so the solid is not closed.
import FreeCAD, os
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "30828", "mesh-to-solid.FCStd"))
for o in doc.Objects:
    print(o.Name, o.TypeId, o.Label)
# touch only the PartDesign features (the mesh-to-solid conversion itself is not in question)
for o in doc.Objects:
    if o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body":
        o.touch()
doc.recompute()
bad = []
for o in doc.Objects:
    if not hasattr(o, "Shape") or o.TypeId.startswith("Sketcher") or o.TypeId.startswith("App::"):
        continue
    s = o.Shape
    v = (not s.isNull()) and s.isValid()
    print(o.Name, o.TypeId, "state", o.State, "valid", v, "solids", 0 if s.isNull() else len(s.Solids),
          "faces", 0 if s.isNull() else len(s.Faces), "volume", 0 if s.isNull() else round(s.Volume, 2))
    if o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body" and ("Invalid" in o.State or not v):
        bad.append(o.Name)
print("REPRODUCED (%s)" % bad if bad else "NOT_REPRODUCED")
