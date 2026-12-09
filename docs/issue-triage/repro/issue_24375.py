# Issue 24375: Pad with Refine=True leaves an edge that only goes away after editing the Pad.
# Check: after recompute, does removeSplitter() still simplify the pad results?
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/24375/edge.refine.problem.FCStd")
doc.recompute()
bad = []
def check(tag):
    for n in ("Pad", "Pad001", "Pad018"):
        o = doc.getObject(n)
        s = o.Shape
        r = s.removeSplitter()
        print("%-10s %-8s Refine=%s faces=%d edges=%d  after removeSplitter faces=%d edges=%d" % (tag, n, o.Refine, len(s.Faces), len(s.Edges), len(r.Faces), len(r.Edges)))
        if len(r.Faces) < len(s.Faces) and tag == "recompute":
            bad.append(n)
check("stored")
check("recompute")
for o in doc.Objects: o.touch()
doc.recompute()
check("touchall")
if bad:
    print("REPRODUCED: refined pads still have splitter faces:", bad)
else:
    print("NOT_REPRODUCED: pad results are already fully refined")
