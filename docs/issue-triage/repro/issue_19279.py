# Issue 19279: Draft ortho array (Link array) with ExpandArray=True and AlwaysSyncPlacement=False
# does not move its elements when the array parameters change and the document is recomputed.
import FreeCAD as App, shutil, tempfile, os
t = tempfile.mkdtemp(); f = os.path.join(t, "a.FCStd")
shutil.copy(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b30_19279/Exp_array.FCStd", f)
d = App.openDocument(f)
a = d.getObject("Array")
print("ExpandArray", a.ExpandArray, "AlwaysSyncPlacement", a.AlwaysSyncPlacement)
d.recompute()
els = [o for o in d.Objects if o.Name.startswith("Array_i")]
def xs(): return sorted(set(round(o.Placement.Base.x, 3) for o in els))
print("element x before:", xs())
a.IntervalX = App.Vector(2000, 0, 0)
d.recompute()
got = xs()
print("element x after IntervalX=2000:", got)
steps = sorted(set(round(b - a_, 3) for a_, b in zip(got, got[1:])))
print("spacing:", steps)
if steps != [2000.0]:
    print("REPRODUCED: expanded elements did not follow the new interval after recompute")
else:
    print("NOT_REPRODUCED: elements follow the new interval")
a.AlwaysSyncPlacement = True; d.recompute()
print("with AlwaysSyncPlacement=True:", xs())
