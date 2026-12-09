# Issue 25961: Part_Mirror on an App::Part does not mirror objects inside a nested App::Part.
import os
import FreeCAD as App, Part
doc = App.newDocument("m")
outer = doc.addObject("App::Part", "Outer")
inner = doc.addObject("App::Part", "Inner")
outer.addObject(inner)
b1 = doc.addObject("Part::Box", "BoxTop"); outer.addObject(b1)
b2 = doc.addObject("Part::Box", "BoxNested"); b2.Placement.Base = App.Vector(20, 0, 0); inner.addObject(b2)
inner.Visibility = False   # nested container hidden, its box visible (case from PR #30098)
b2.Visibility = True
doc.recompute()
m = doc.addObject("Part::Mirroring", "Mirror")
m.Source = outer
m.Normal = App.Vector(1, 0, 0)
m.Base = App.Vector(0, 0, 0)
doc.recompute()
src = Part.getShape(outer)
print("source solids:", len(src.Solids), "volume:", round(src.Volume, 3))
print("mirror solids:", len(m.Shape.Solids), "volume:", round(m.Shape.Volume, 3), "bbox:", m.Shape.BoundBox)
# also check the original file from the report
d2 = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b21_25961/test917-ko.FCStd")
for o in d2.Objects: o.touch()
d2.recompute()
ps = Part.getShape(d2.getObject("Part")); ms = d2.getObject("Mirror").Shape
print("file: Part solids", len(ps.Solids), "vol", round(ps.Volume, 1), "| Mirror solids", len(ms.Solids), "vol", round(ms.Volume, 1))
if len(m.Shape.Solids) < len(src.Solids) or abs(m.Shape.Volume - src.Volume) > 1e-6:
    print("REPRODUCED: nested App::Part content missing from the mirror")
else:
    print("NOT_REPRODUCED: mirror contains all solids")
