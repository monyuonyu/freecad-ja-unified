# Issue 17374: when a shape becomes an empty compound the 3D view keeps the old tessellation ("phantom").
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
from pivy import coin
import sys
LOG=open("/tmp/b40/17374.log","w")
def P(*a):
    print(*a, flush=True); LOG.write(" ".join(map(str,a))+"\n"); LOG.flush()
def npts(vp):
    sa = coin.SoSearchAction(); sa.setType(coin.SoCoordinate3.getClassTypeId()); sa.setInterest(coin.SoSearchAction.ALL)
    sa.apply(vp.RootNode)
    return sum(p.getTail().point.getNum() for p in sa.getPaths())
P("start")
res = []
doc = App.newDocument("T")
# case 1: Part compound emptied
b = doc.addObject("Part::Box", "Box")
c = doc.addObject("Part::Compound", "Comp"); c.Links = [b]; doc.recompute()
P("built"); n1 = npts(c.ViewObject)
c.Links = []; doc.recompute(); Gui.updateGui()
n2 = npts(c.ViewObject)
P("compound: points before", n1, "after emptying", n2, "shape null", c.Shape.isNull(), "nshapes", len(c.Shape.SubShapes))
P("case1 done")
if n2 > 0: res.append("Part::Compound keeps %d points after it became empty" % n2)
# case 2: PartDesign body: additive box minus same subtractive box (after first leaving a remainder)
body = doc.addObject("PartDesign::Body", "Body")
ab = body.newObject("PartDesign::AdditiveBox", "AB")
sb = body.newObject("PartDesign::SubtractiveBox", "SB"); sb.Length = 5; doc.recompute(); Gui.updateGui()
n3 = npts(sb.ViewObject); nb3 = npts(body.ViewObject)
sb.Length = 10; doc.recompute(); Gui.updateGui()
n4 = npts(sb.ViewObject); nb4 = npts(body.ViewObject); P("body vp points", nb3, "->", nb4, "body shape faces", len(body.Shape.Faces))
P("body: tip points with remainder", n3, "after full cut", n4, "shape null", sb.Shape.isNull(), "faces", len(sb.Shape.Faces), "state", sb.State)
if nb4 > 0 and len(body.Shape.Faces) == 0: res.append("Body view keeps %d points" % nb4)
if n4 > 0 and len(sb.Shape.Faces) == 0: res.append("SubtractiveBox keeps %d points of old shape" % n4)
P(("REPRODUCED: " + "; ".join(res)) if res else "NOT_REPRODUCED: view emptied")
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
QtCore.QTimer.singleShot(2000, lambda: __import__("os")._exit(0))
