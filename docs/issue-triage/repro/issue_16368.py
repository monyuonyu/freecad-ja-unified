# Issue 16368: expanded Draft link array with AlwaysSyncPlacement -> "still touched after recompute" for every element.
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/16368/a.FCStd")
doc.recompute()
arr = [o for o in doc.Objects if hasattr(o, "AlwaysSyncPlacement")][0]
print("array", arr.Name, arr.TypeId, "ExpandArray", getattr(arr, "ExpandArray", None), "AlwaysSyncPlacement", arr.AlwaysSyncPlacement, "elements", len(arr.ElementList) if hasattr(arr, "ElementList") else None)
doc.recompute()
if hasattr(arr, "Center"): arr.Center = arr.Center + App.Vector(5, 0, 0)
else: arr.touch()
doc.recompute()
touched = [o.Name for o in doc.Objects if "Touched" in o.State]
print("touched after recompute:", touched)
arr.touch(); doc.recompute()
touched2 = [o.Name for o in doc.Objects if "Touched" in o.State]
print("touched after plain recompute:", touched2)
if touched or touched2: print("REPRODUCED: objects still touched after recompute:", sorted(set(touched + touched2)))
else: print("NOT_REPRODUCED")
