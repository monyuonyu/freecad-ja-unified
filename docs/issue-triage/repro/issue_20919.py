# Issue 20919: after marking the whole tree to recompute, recompute of the reporter's file
# (Loft + Extrude -> MultiFuse) succeeds only sometimes.
import FreeCAD as App, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "20919", "recompute_fails.FCStd")
d = App.openDocument(F)
def state():
    f = d.getObject("Fusion")
    return (f.getStatusString(), len(f.Shape.Solids), f.Shape.isValid(), round(f.Shape.Volume, 1))
d.recompute(); seen = [state()]
for i in range(10):
    for o in d.Objects: o.touch()
    d.recompute(); seen.append(state())
print("Fusion after each recompute:", seen)
bad = [s for s in seen if s[0] != "Valid" or s[1] != 1 or not s[2]]
if bad or len(set(seen)) > 1: print("REPRODUCED: recompute results differ / fail:", set(seen))
else: print("NOT_REPRODUCED: 11 recomputes, all Valid with the same single valid solid", seen[0])
