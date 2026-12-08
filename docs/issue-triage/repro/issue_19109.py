# Issue 19109: a sketch pattern driven by one diameter gets garbled when the diameter is
# changed in one big step (500 -> 100), but is fine in small steps.
import FreeCAD as App, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "19109", "ShowerheadPattern_.FCStd")
def pattern(doc):
    s = doc.getObject("Sketch"); D = doc.getObject("VarSet").Diameter.Value
    return [(round(g.Center.x / D, 4), round(g.Center.y / D, 4)) for g in s.Geometry if hasattr(g, "Radius")]
def run(steps):
    doc = App.openDocument(F); doc.recompute()
    D0 = doc.getObject("VarSet").Diameter.Value
    ref = pattern(doc)
    for v in steps:
        doc.getObject("VarSet").Diameter = v; doc.recompute()
    got = pattern(doc); App.closeDocument(doc.Name)
    err = max(abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(ref, got))
    return D0, err
D0, e1 = run([100])
_, e2 = run([400, 300, 220, 160, 120, 100])
print("start diameter", D0, "| one step to 100: max pattern drift %.4f | small steps: %.4f" % (e1, e2))
if e1 > 0.01: print("REPRODUCED: one big change garbles the circle pattern (drift %.3f of D)" % e1)
else: print("NOT_REPRODUCED: pattern keeps its shape")
