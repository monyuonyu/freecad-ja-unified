# Issue 18566: PartDesign AdditiveHelix with Refine=True produces an invalid shape.
import os
import FreeCAD as App, glob, sys
f = glob.glob(os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/18566/example/*.FCStd")[0]
d = App.openDocument(f)
d.recompute()
bad = []
for o in d.Objects:
    if o.TypeId == "PartDesign::AdditiveHelix":
        s = o.Shape
        v = s.isValid() if not s.isNull() else None
        print(o.Name, o.Label, "Refine", o.Refine, "valid", v, "state", o.State, "solids", len(s.Solids) if not s.isNull() else 0, flush=True)
        if v is False or "Invalid" in o.State: bad.append((o.Name, o.Refine))
        if v is False and o.Refine:
            o.Refine = False; d.recompute()
            print("  with Refine=False valid:", o.Shape.isValid(), o.State, flush=True)
for o in d.Objects:
    if "Invalid" in o.State or "Error" in str(o.State): print("ERRSTATE", o.Name, o.State)
if bad: print("REPRODUCED: invalid helix shapes", bad)
else: print("NOT_REPRODUCED: all helix features valid")
