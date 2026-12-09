# Issue 29413: Part Explode Compound / CompoundFilter (single item) drops the child's Placement
import os
import FreeCAD as App, Part
import CompoundTools.CompoundFilter as CF
doc = App.newDocument("t")
b1 = doc.addObject("Part::Box", "Box"); b1.Placement.Base = App.Vector(0, 0, 0)
b2 = doc.addObject("Part::Box", "Box001"); b2.Placement.Base = App.Vector(30, 20, 5)
c = doc.addObject("Part::Compound", "Compound"); c.Links = [b1, b2]
doc.recompute()
f = CF.makeCompoundFilter("CF")
f.Base = c; f.FilterType = "specific items"; f.items = "1"
doc.recompute()
bb_orig = b2.Shape.BoundBox
bb_f = f.Shape.BoundBox
print("orig  :", bb_orig.XMin, bb_orig.YMin, bb_orig.ZMin)
print("filter:", bb_f.XMin, bb_f.YMin, bb_f.ZMin)
# direct API check, as the reporter describes
sh = c.Shape.childShapes()[1]
print("child placement:", sh.Placement.Base)
cp = sh.copy(); cp.transformShape(cp.Placement.toMatrix(), True); cp.Placement = App.Placement()
print("transformShape(copy) then reset placement -> XMin", cp.BoundBox.XMin)
if abs(bb_orig.XMin - bb_f.XMin) > 1e-6 or abs(bb_orig.YMin - bb_f.YMin) > 1e-6:
    print("REPRODUCED: filtered single item moved from", bb_orig.XMin, "to", bb_f.XMin)
else:
    print("NOT_REPRODUCED: filtered item stays at its placement")
# reporter's file: item 0 is a box at x=-15
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/29413/explodecompoundbug1.zip")
g = d.getObject("CompoundFilter"); g.items = "0"; d.recompute()
print("reporter file item0 XMin:", g.Shape.BoundBox.XMin, "(expected -15)")
print("REPRODUCED (file)" if abs(g.Shape.BoundBox.XMin + 15) > 1e-6 else "NOT_REPRODUCED (file)")
