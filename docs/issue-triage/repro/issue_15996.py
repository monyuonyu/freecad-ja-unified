# Issue 15996: sketch made from imported SVG (Draft2Sketch) shows empty in sketch edit mode.
# GUI: open the reporter's file, enter edit mode, count curve points drawn in the scene. Log -> /tmp/b40/15996.log
import os
import FreeCAD as App, FreeCADGui as Gui, traceback
from PySide import QtCore
from pivy import coin
L = open("/tmp/b40/15996.log", "w")
def P(*a): L.write(" ".join(map(str, a)) + "\n"); L.flush()
def flush(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
def coords(node):
    sa = coin.SoSearchAction(); sa.setType(coin.SoCoordinate3.getClassTypeId()); sa.setInterest(coin.SoSearchAction.ALL); sa.setSearchingAll(True)
    sa.apply(node); return sum(p.getTail().point.getNum() for p in sa.getPaths())
res = "NOT_REPRODUCED"
try:
    d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/15996/a/RVC_Enduro2024.FCStd")
    sk = [o for o in d.Objects if o.TypeId == "Sketcher::SketchObject"][0]
    P("sketch", sk.Name, "geometry", sk.GeometryCount, "constraints", sk.ConstraintCount, "short bsplines", sorted(round(g.length(), 6) for g in sk.Geometry)[:4])
    Gui.activateWorkbench("SketcherWorkbench")
    view = Gui.ActiveDocument.ActiveView
    sg = view.getSceneGraph()
    n0 = coords(sg)
    Gui.ActiveDocument.setEdit(sk.Name); flush(1500)
    n1 = coords(sg)
    Gui.SendMsgToActiveView("ViewFit"); flush(300); view.saveImage("/tmp/b40/15996_edit.png", 800, 600, "White")
    P("scene points before edit", n0, "in edit", n1, "in edit?", Gui.ActiveDocument.getInEdit() is not None)
    vp = sk.ViewObject
    # points of the sketch edit curves only: compare to non-edit display of the sketch
    if n1 <= n0 * 0.5 or n1 == 0:
        res = "REPRODUCED: sketch shows fewer/no curve points in edit mode (%d -> %d)" % (n0, n1)
    else:
        res = "NOT_REPRODUCED: edit mode draws curves (%d points vs %d before)" % (n1, n0)
    Gui.ActiveDocument.resetEdit(); flush(300)
except Exception:
    P(traceback.format_exc())
P(res)
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
QtCore.QTimer.singleShot(3000, lambda: __import__("os")._exit(0))
