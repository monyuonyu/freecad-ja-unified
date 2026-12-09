# Issue 24400: Part Compound made from tree-selected objects ignores groups/containers.
# Compound.Links = [Group(Box), Cylinder]; Compound001.Links = [BuildingPart (BIM container)].
import os
import FreeCAD as App, Part
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/24400/Compaund_Problem.FCStd")
for o in d.Objects: o.touch()
d.recompute()
for c in (d.Compound, d.Compound001):
    want = sum(len(Part.getShape(l).Solids) for l in c.Links)
    print(c.Name, "links", [l.Name for l in c.Links], "solids in compound:", len(c.Shape.Solids),
          " solids Part.getShape sees in links:", want, " valid:", c.isValid(), c.getStatusString())
bad = [c.Name for c in (d.Compound, d.Compound001)
       if len(c.Shape.Solids) < sum(len(Part.getShape(l).Solids) for l in c.Links)]
if len(d.Compound.Shape.Solids) < 2: bad.append("file Compound: Box inside Group missing (expected Box+Cylinder)")
# synthetic: plain group
d2 = App.newDocument("syn")
g = d2.addObject("App::DocumentObjectGroup", "G"); bx = d2.addObject("Part::Box", "B"); g.addObject(bx)
cy = d2.addObject("Part::Cylinder", "C")
cp = d2.addObject("Part::Compound", "Cp"); cp.Links = [g, cy]
d2.recompute()
print("synthetic Compound of [Group(Box), Cylinder], all visible: solids", len(cp.Shape.Solids))
# The GUI command hides the linked objects (and hiding a group hides its children), as in the file.
g.Visibility = False; bx.Visibility = False; cy.Visibility = False
cp.touch(); d2.recompute()
print("synthetic, after hiding like the GUI does: solids", len(cp.Shape.Solids))
if len(cp.Shape.Solids) < 2: bad.append("synthetic(hidden)")
if bad:
    print("REPRODUCED: compound drops the contents of groups/containers:", bad)
else:
    print("NOT_REPRODUCED: groups' contents are included")
