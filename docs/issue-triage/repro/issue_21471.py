# Issue 21471: the last Pad shows a wrong shape until the whole tree is marked and recomputed.
# Compare the shapes after a normal recompute with those after a forced full recompute, and
# check the second file (Refine on the last pad).
import FreeCAD as App, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "21471")
def snap(d):
    return {o.Name: (o.getStatusString()[:50], len(o.Shape.Solids), round(o.Shape.Volume, 2), o.Shape.isValid())
            for o in d.Objects if o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body" and hasattr(o, "Shape")}
rep = []
for fn in ("bug.FCStd", "broken-21471.FCStd"):
    d = App.openDocument(os.path.join(D, fn))
    d.recompute(); a = snap(d)
    for o in d.Objects: o.touch()
    d.recompute(); b = snap(d)
    print(fn, "\n  normal:", a, "\n  full  :", b)
    if a != b: rep.append("%s: normal and full recompute differ" % fn)
    bad = {k: v for k, v in b.items() if v[0] != "Valid" or not v[3]}
    if bad: rep.append("%s: features fail or are invalid after full recompute: %s" % (fn, bad))
    if fn.startswith("broken"):
        p3 = d.getObject("Pad003")
        print("  Refine per pad:", [(o.Name, o.Refine) for o in d.Objects if hasattr(o, "Refine")])
        for r in (False, True):
            p3.Refine = r; d.recompute()
            print("  Pad003 Refine=%s ->" % r, p3.getStatusString()[:60], len(p3.Shape.Solids), round(p3.Shape.Volume, 2), p3.Shape.isValid())
            if not r and p3.isValid(): rep.append("Pad003 works with Refine=False but fails with Refine=True")
    App.closeDocument(d.Name)
if rep: print("REPRODUCED:", "; ".join(rep))
else: print("NOT_REPRODUCED: both files give the same valid shapes with normal and full recompute")
