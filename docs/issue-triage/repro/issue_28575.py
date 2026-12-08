# Issue 28575: yo.FCStd saved in 1.0.2 fails to recompute in 1.1/dev: "Pad033: Result has multiple solids"
# (the Pad uses a selection of edges of its sketch, 1.1 may take the whole sketch).
# Check: open, touch every feature, recompute, report errors and the Pad's Profile sub-elements.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/28575/yo.FCStd")
for o in doc.Objects:
    o.touch()
doc.recompute()
pad = doc.getObject("Pad033")
print("Pad033 Profile", pad.Profile, "UseAllEdges", getattr(pad, "UseAllEdges", None))
bad = [(o.Name, o.State) for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
for o in doc.Objects:
    if o.TypeId.startswith("PartDesign::") and hasattr(o, "Shape"):
        print("  %s valid %s solids %d" % (o.Name, o.Shape.isValid(), len(o.Shape.Solids)))
print("errors", bad)
if bad:
    print("REPRODUCED: recompute errors %s" % bad)
else:
    print("NOT_REPRODUCED: all features recomputed")
