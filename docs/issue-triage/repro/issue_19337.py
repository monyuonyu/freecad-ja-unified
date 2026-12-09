# Issue 19337: crash when the chamfers of two polar-patterned rings of holes grow to ~1 mm and touch.
# Set Chamfer003 ("Chamfer 1") and Chamfer004 ("Chamfer 2") from 0.9 to 1.0 mm and recompute.
# A crash shows up as the process dying (no final line); a freeze as the outer timeout.
import os
import FreeCAD as App, time, sys
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/19337/chetkata.FCStd")
t = time.time(); doc.recompute(); print("initial recompute %.1fs" % (time.time() - t)); sys.stdout.flush()
for n in ("Chamfer003", "Chamfer004"):
    doc.getObject(n).Size = 1.0
t = time.time(); doc.recompute(); dt = time.time() - t
bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
print("recompute after 1.0 mm chamfers %.1fs, objects in error: %s" % (dt, bad))
print("NOT_REPRODUCED (no crash; recompute finished)")
