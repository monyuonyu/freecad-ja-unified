# Issue 26508: in the reporter's file a PartDesign Groove after an AdditiveHelix leaves the Body
# empty ("Bnd_Box is void" / nothing shown). Recompute the file and look at the Groove and the Body.
import os
import FreeCAD as App
path = os.path.join(os.environ["TRIAGE_DL"], "26508", "tray.FCStd")
doc = App.openDocument(path)
for o in doc.Objects:
    o.touch()
doc.recompute()
# the file stops before the Groove: make it like the report (Groove of Sketch005 around the Z axis)
body = doc.getObject("Body")
sk5 = doc.getObject("Sketch005")
print("Sketch005 placement", sk5.Placement, "edges", len(sk5.Shape.Edges))
groove = body.newObject("PartDesign::Groove", "Groove")
groove.Profile = sk5
groove.ReferenceAxis = (doc.getObject("Z_Axis"), [""])
groove.Angle = 360
doc.recompute()
bad = []
for o in doc.Objects:
    if o.isDerivedFrom("PartDesign::Feature") or o.isDerivedFrom("PartDesign::Body"):
        sh = o.Shape
        info = "null" if sh.isNull() else "valid=%s vol=%.3f solids=%d" % (sh.isValid(), sh.Volume, len(sh.Solids))
        print(o.Name, o.TypeId, o.State, info)
        if ("Groove" in o.TypeId or o.isDerivedFrom("PartDesign::Body")) and (sh.isNull() or sh.Volume < 1e-6 or "Invalid" in o.State):
            bad.append(o.Name)
print(("REPRODUCED empty or failing: %s" % bad) if bad else "NOT_REPRODUCED")
