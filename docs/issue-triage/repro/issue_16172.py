# Issue 16172: vertical Distance dimension between two horizontal edges: the text side depends on selection order.
# The GUI puts the text on one side of the line from start->end of getLinearPoints(); if the order of the
# points flips with the selection order, the text flips side.
import FreeCAD as App, TechDraw
d = App.newDocument("T")
box = d.addObject("Part::Box", "Box"); box.Length = 40; box.Width = 20; box.Height = 30
page = d.addObject("TechDraw::DrawPage", "Page")
tpl = d.addObject("TechDraw::DrawSVGTemplate", "Template"); page.Template = tpl
v = d.addObject("TechDraw::DrawViewPart", "View"); page.addView(v); v.Source = [box]; v.Direction = App.Vector(0, -1, 0)
d.recompute()
horiz = []
for i, e in enumerate(v.getVisibleEdges()):
    p0, p1 = e.Vertexes[0].Point, e.Vertexes[-1].Point
    if abs(p0.y - p1.y) < 1e-6 and abs(p0.x - p1.x) > 1e-6: horiz.append(("Edge%d" % i, p0.y))
print("horizontal edges", horiz, flush=True)
(a, ya), (b, yb) = horiz[0], horiz[1]
res = {}
for name, refs, typ in (("AB", [a, b], "Distance"), ("BA", [b, a], "Distance"), ("AB_Y", [a, b], "DistanceY"), ("BA_Y", [b, a], "DistanceY")):
    dim = d.addObject("TechDraw::DrawViewDimension", "Dim" + name)
    dim.Type = typ; dim.MeasureType = "Projected"; dim.References2D = [(v, r) for r in refs]
    page.addView(dim); d.recompute()
    lp = dim.getLinearPoints()
    direc = (lp[1] - lp[0]); direc.normalize()
    res[name] = (round(direc.y, 6), round(direc.x, 6))
    print(name, typ, "value", dim.getRawValue(), "linear points", lp[0], lp[1], "dir", res[name], flush=True)
if res["AB"] != res["BA"]:
    print("REPRODUCED: Distance dimension direction (and so text side) depends on selection order:", res["AB"], res["BA"])
else:
    print("NOT_REPRODUCED: same direction for both selection orders")
