# Issue 26815: Mirrored018 (Base XZ plane, after Fillet022) - refine fails with an empty message.
# 1.0.2 turned this into an error; upstream dev only prints "Refine failed:".
# Here we check whether refine (modelRefine / removeSplitter) fails on the mirrored result.
import os
import FreeCAD as App, Part
F = os.environ.get("TRIAGE_PILOT", ".") + "/files01/26815/broken-mirror-minimal.1.0.2.FCStd"
doc = App.openDocument(F)
for o in doc.Objects:
    o.touch()
doc.recompute()
m = doc.getObject("Mirrored018")
print("state:", m.State, "refine:", m.Refine, "faces:", len(m.Shape.Faces))
m.Refine = False
m.touch(); doc.recompute()
raw = m.Shape.copy()
print("unrefined faces:", len(raw.Faces), "valid:", raw.isValid())
try:
    r = raw.removeSplitter()
    print("removeSplitter ok, faces:", len(r.Faces))
    ok = True
except Exception as e:
    print("removeSplitter raised:", type(e).__name__, repr(str(e)))
    ok = False
if not ok:
    print("REPRODUCED: refine of Mirrored018 result fails (empty message); mirror itself no longer errors")
else:
    print("NOT_REPRODUCED: refine works")
