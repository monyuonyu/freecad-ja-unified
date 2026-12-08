# Issue 17735: Surface "Fill boundary curves" (Surface::GeomFillSurface) with three edges -- two lines meeting
# at 90 deg and an arc concave towards the corner -- fails with "Curves are disjoint" when the edges are given
# in the order arc, line, line (other orders work). Upstream traced it to OCC GeomFill_BSplineCurves Arrange()
# (OCCT #386, fixed for OCCT >= 8.0.0). Check: build the three edges, try all three cyclic orders.
import FreeCAD as App, Part
V = App.Vector
doc = App.newDocument("r17735")
arc = doc.addObject("Part::Feature", "Arc")
arc.Shape = Part.Edge(Part.ArcOfCircle(Part.Circle(V(10, 10, 0), V(0, 0, 1), 10), 3.14159265358979, 1.5 * 3.14159265358979))
l1 = doc.addObject("Part::Feature", "L1"); l1.Shape = Part.makeLine(V(0, 0, 0), V(10, 0, 0))
l2 = doc.addObject("Part::Feature", "L2"); l2.Shape = Part.makeLine(V(0, 0, 0), V(0, 10, 0))
doc.recompute()
print("arc ends", arc.Shape.Vertexes[0].Point, arc.Shape.Vertexes[1].Point)
fails = []
for order in ([arc, l1, l2], [l1, l2, arc], [l2, arc, l1], [arc, l2, l1]):
    f = doc.addObject("Surface::GeomFillSurface", "Fill")
    f.BoundaryList = [(o, "Edge1") for o in order]
    doc.recompute()
    names = [o.Name for o in order]
    ok = f.isValid() and not f.Shape.isNull() and len(f.Shape.Faces) == 1
    print(names, "state", f.State, "ok", ok)
    if not ok:
        fails.append(names)
if fails:
    print("REPRODUCED: fill fails for orders", fails)
else:
    print("NOT_REPRODUCED: all edge orders give a face")
