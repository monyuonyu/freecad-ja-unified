# Issue 25063: PartDesign PolarPattern of the last feature (Pocket) crashes FreeCAD (OCC, with Refine).
import os
import FreeCAD as App, sys
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/25063/doc.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
body = doc.Body
pocket = doc.Pocket
print("Pocket refine:", pocket.Refine, "state", pocket.State)
pp = body.newObject("PartDesign::PolarPattern", "PolarPattern")
pp.Originals = [pocket]
pp.Axis = (doc.getObject("Sketch001"), ["N_Axis"])
pp.Refine = pocket.Refine
print("occurrences", pp.Occurrences, "refine", pp.Refine); sys.stdout.flush()
doc.recompute()
print("state", pp.State, "valid shape", pp.Shape.isValid(), "solids", len(pp.Shape.Solids))
import Part
print("OCC", Part.OCC_VERSION)
bad = "Invalid" in pp.State or not pp.Shape.isValid()
zaxis = [o for o in body.Origin.OriginFeatures if o.Role == "Z_Axis"][0]
for ax in ((zaxis, [""]), (doc.Sketch001, ["V_Axis"]), (doc.Sketch001, ["H_Axis"])):
    for n in (2, 3, 6, 12):
        pp.Axis = ax; pp.Occurrences = n; doc.recompute()
        st = pp.State; v = pp.Shape.isValid()
        print("axis", ax[0].Name, ax[1], "n", n, st, "valid", v); sys.stdout.flush()
        bad = bad or ("Invalid" in st) or not v
if bad:
    print("REPRODUCED: polar pattern fails (no crash)")
else:
    print("NOT_REPRODUCED: polar pattern computed without crash")
