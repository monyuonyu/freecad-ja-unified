# Issue 32645: a Pad whose profile is tangent to the inner cylinder at its seam edge gives an invalid
# solid without an error, and every later feature fails. Recompute the file and check validity.
import FreeCAD, os
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "32645", "bug0913.FCStd"))
for o in doc.Objects:
    o.touch()
doc.recompute()
bad = []
for o in doc.Objects:
    if o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body":
        s = o.Shape
        v = (not s.isNull()) and s.isValid()
        print(o.Name, o.TypeId, "state", o.State, "valid", v, "solids", len(s.Solids) if not s.isNull() else 0)
        if "Invalid" in o.State or not v:
            bad.append(o.Name)
silent = [n for n in bad if "Invalid" not in doc.getObject(n).State]
print("REPRODUCED (invalid: %s; silent invalid: %s)" % (bad, silent) if bad else "NOT_REPRODUCED")
