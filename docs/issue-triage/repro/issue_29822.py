# Issue 29822: measuring on an App::Link whose Scale is not 1 gives wrong results (the scale is
# ignored). A 10 mm Part box, a Link to it with Scale 2 and moved away; Measure::MeasureDistance
# between two opposite corners (Vertex1, Vertex8) of the link, compared with the scaled shape
# that the link itself reports (link.getSubObject("Vertex1")).
import FreeCAD as App
import Measure  # noqa: F401  (registers Measure::MeasureDistance)
doc = App.newDocument("M")
box = doc.addObject("Part::Box", "Box")
doc.recompute()
link = doc.addObject("App::Link", "Link")
link.LinkedObject = box
link.Scale = 2.0
link.Placement.Base = App.Vector(100, 0, 0)
doc.recompute()
p1 = link.getSubObject("Vertex1").Point
p8 = link.getSubObject("Vertex8").Point
expected = (p8 - p1).Length
md = doc.addObject("Measure::MeasureDistance", "Distance")
md.Element1 = (link, ["Vertex1"])
md.Element2 = (link, ["Vertex8"])
doc.recompute()
got = md.Distance.Value
print("link vertices %s %s, expected %.4f, MeasureDistance %.4f" % (p1, p8, expected, got))
if abs(got - expected) > 1e-6:
    print("REPRODUCED: MeasureDistance on a link with Scale 2 gives %.4f instead of %.4f" % (got, expected))
else:
    print("NOT_REPRODUCED: MeasureDistance takes the link's scale into account (%.4f)" % got)
