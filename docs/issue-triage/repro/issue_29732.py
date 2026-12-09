# Issue 29732: Part > Create a copy > Refine shape crashes on "workpiece001 (Solid)".
# The GUI command creates a Part::Refine with Source = the object. Run under timeout; a segfault = REPRODUCED.
import os
import time, FreeCAD as App, Part
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/29732/Refined.FCStd")
src = d.getObject("workpiece001_solid")
print("faces:", len(src.Shape.Faces), "valid:", src.Shape.isValid(), flush=True)
t = time.time()
r = d.addObject("Part::Refine", "Refine")
r.Source = src
d.recompute()
print("Part::Refine recompute %.1fs state=%s faces=%d" % (time.time() - t, r.State, len(r.Shape.Faces)), flush=True)
t = time.time()
s = src.Shape.removeSplitter()
print("removeSplitter %.1fs faces=%d" % (time.time() - t, len(s.Faces)), flush=True)
print("NOT_REPRODUCED: no crash in headless refine", flush=True)
