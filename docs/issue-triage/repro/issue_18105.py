# Issue 18105: Pad/Pocket after a modeled-thread Hole fails ("Removing splitter failed") / invalid
import os
import FreeCAD as App, glob
bad = []
for f in sorted(glob.glob(os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/18105/*.FCStd")):
    d = App.openDocument(f)
    for o in d.Objects: o.touch()
    d.recompute()
    for o in d.Objects:
        if o.TypeId.startswith("PartDesign::") and o.TypeId not in ("PartDesign::Body",) and hasattr(o, "Shape"):
            st = o.State
            v = None if o.Shape.isNull() else o.Shape.isValid()
            if o.TypeId == "PartDesign::Hole": print(f.split("/")[-1], o.Name, "ModelThread", o.ModelThread, st, v, flush=True)
            if "Invalid" in st or "Error" in st or v is False:
                print(f.split("/")[-1], "BAD", o.Name, o.TypeId, st, v, flush=True); bad.append((f.split("/")[-1], o.Name))
    App.closeDocument(d.Name)
print(("REPRODUCED: " + str(bad)) if bad else "NOT_REPRODUCED: all features recompute valid")
