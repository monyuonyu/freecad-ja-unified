# Issue 20096: changing a 20 mm dimension of Sketch003 to 28 mm breaks a later sketch/feature
# (toponaming auto-change not triggered). The issue does not say which 20 mm constraint, so try each.
import FreeCAD as App, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "20096", "autohange-test-2.FCStd")
broken = {}
for idx in (29, 65, 69):
    d = App.openDocument(F); d.recompute()
    before = {o.Name for o in d.Objects if not o.isValid()}
    s = d.getObject("Sketch003"); s.setDatum(idx, App.Units.Quantity("28 mm")); d.recompute()
    after = [(o.Name, o.getStatusString()[:70]) for o in d.Objects if not o.isValid() and o.Name not in before]
    miss = [(o.Name, len(o.ExternalGeometry)) for o in d.findObjects("Sketcher::SketchObject") if "Invalid" in o.State]
    print("constraint", idx, s.Constraints[idx].Type, "-> newly invalid:", after, flush=True)
    if after: broken[idx] = after
    App.closeDocument(d.Name)
if broken: print("REPRODUCED: changing the 20 mm dimension breaks:", broken)
else: print("NOT_REPRODUCED: no object becomes invalid after 20 -> 28 mm (but the exact constraint is a guess)")
