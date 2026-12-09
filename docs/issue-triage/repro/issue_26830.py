# Issue 26830: Compound filter (made like Part_CompoundFilter: window-volume 80..100%) on
# BooleanFragments (CompSolid) drops a block whose placement was modified.
import os
import FreeCAD as App, Part
import CompoundTools.CompoundFilter as CF
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/26830/doc.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
a, b, bf = doc.Extrude, doc.Extrude001, doc.BooleanFragments
print("A bbox", a.Shape.BoundBox, "vol %.1f" % a.Shape.Volume)
print("B bbox", b.Shape.BoundBox, "vol %.1f" % b.Shape.Volume, "placement", b.Placement)
print("distance A-B: %.6g" % a.Shape.distToShape(b.Shape)[0], " common volume: %.6g" % a.Shape.common(b.Shape).Volume)
ch = bf.Shape.childShapes()
print("BooleanFragments children:", [(c.ShapeType, len(c.Solids)) for c in ch])
f = CF.makeCompoundFilter(name="CompoundFilter")
f.Base = bf
f.FilterType = "window-volume"
doc.recompute()
print("filter state", f.State, "solids out:", len(f.Shape.Solids), "of", len(bf.Shape.Solids))
if len(f.Shape.Solids) < len(bf.Shape.Solids):
    print("REPRODUCED: compound filter dropped a solid")
else:
    print("NOT_REPRODUCED: both solids kept")
