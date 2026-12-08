# Issue 18703: in sketch edit mode, moving geometry from Python (sketch.moveGeometry) updates the
# Geometry property but the 3D view is not redrawn until a recompute. GUI: open a sketch for editing,
# move a line end point from Python, read the drawn point coordinates (PointsCoordinate0) back.
# Output goes to the real stdout (the GUI's print goes to the Report view).
import FreeCAD as App, FreeCADGui as Gui, Part, os, sys, traceback
from PySide import QtCore
def out(*a):
    sys.__stdout__.write(" ".join(str(x) for x in a) + "\n"); sys.__stdout__.flush()
def run():
    try:
        from PySide import QtWidgets
        from pivy import coin
        def flush(n=20):
            for _ in range(n):
                QtWidgets.QApplication.processEvents()
        doc = App.newDocument("MoveRedraw")
        sk = doc.addObject("Sketcher::SketchObject", "Sketch")
        sk.addGeometry(Part.LineSegment(App.Vector(0, 0, 0), App.Vector(10, 0, 0)))
        doc.recompute()
        Gui.getDocument(doc.Name).setEdit(sk.Name); flush()
        def drawn():
            s = coin.SoSearchAction(); s.setName("PointsCoordinate0"); s.setSearchingAll(True)
            s.apply(Gui.activeDocument().activeView().getSceneGraph())
            p = s.getPath()
            return [] if p is None else [(round(v[0], 4), round(v[1], 4)) for v in p.getTail().point.getValues()]
        out("before", drawn())
        sk.moveGeometry(0, 2, App.Vector(20, 5, 0)); flush()
        pts = drawn()
        out("after moveGeometry", pts, "geometry end", sk.Geometry[0].EndPoint)
        ok = any(abs(x - 20) < 1e-3 and abs(y - 5) < 1e-3 for x, y in pts)
        Gui.ActiveDocument.resetEdit(); flush()
        out("NOT_REPRODUCED" if ok else "REPRODUCED (moved point not drawn in edit mode)")
        App.closeDocument(doc.Name)

    except Exception:
        out(traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(1500, run)
