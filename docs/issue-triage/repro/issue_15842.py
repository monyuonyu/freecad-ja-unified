# Issue 15842: Draft link array with LinkTransform=True displays the base's placement, but its Shape
# (used by Cut/Compound/Body/Clone/Shape2DView...) ignores it.
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/15842/link_transform_ignored.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
arr = doc.PointArray; base = doc.Box
print("LinkTransform", arr.LinkTransform, "base placement", base.Placement.Base)
# what the Link displays: each element at PlacementList[i] * base.Placement
exp = None
for pl in arr.PlacementList:
    s = base.Shape.copy(); s.Placement = pl.multiply(base.Placement)
    exp = s.BoundBox if exp is None else exp.united(s.BoundBox)
print("array Shape bbox:", arr.Shape.BoundBox)
print("expected bbox   :", exp)
print("Compound bbox   :", doc.Compound.Shape.BoundBox)
d = arr.Shape.BoundBox.Center.distanceToPoint(exp.Center)
print(("REPRODUCED: array Shape is off by %.3f (base placement dropped)" % d) if d > 1e-6 else "NOT_REPRODUCED")
