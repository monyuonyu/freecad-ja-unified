# Issue 23347: loading the attached project aborts with uncaught Standard_ConstructionError (macOS report; Detail2 suspected).
# Headless: open the file (the reported abort happens on load), then recompute only the TechDraw pages/views.
# (A full forced recompute of every object ran > 10 min on this laptop, so it is not done here.)
import os
import FreeCAD as App, time, sys
t = time.time()
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/23347/file.FCStd")
print("opened", doc.Name, "objects", len(doc.Objects), "%.0fs" % (time.time() - t)); sys.stdout.flush()
td = [o for o in doc.Objects if o.TypeId.startswith("TechDraw::")]
print("TechDraw objects:", [(o.Name, o.Label, o.TypeId) for o in td if "Detail" in o.TypeId or "Detail" in o.Label]); sys.stdout.flush()
for o in td:
    t = time.time()
    try:
        o.recompute()
    except Exception as e:
        print("recompute", o.Name, "raised", repr(e)[:200])
    if time.time() - t > 5: print("  ", o.Name, "%.0fs" % (time.time() - t)); sys.stdout.flush()
bad = [(o.Name, o.State) for o in td if "Invalid" in o.State or "Error" in o.State]
print("TechDraw objects in error:", bad)
print("NOT_REPRODUCED (opened and recomputed the TechDraw views without abort)")
