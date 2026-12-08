# PR 28635 / issue 18850: TechDraw "Cosmetic 1 Point Circle" (TechDraw_CosmeticCircle) with only the
# center vertex selected: TaskCosmeticCircle::setUiPrimary() computes the radius from mathPoints[1]
# although only one point was passed (read past the end of the vector; crash on some systems,
# a garbage or NaN radius elsewhere).
# Run in the GUI (FreeCAD, not FreeCADCmd). Opens the task with 1 vertex and with 2 vertices
# selected and prints the radius shown. REPRODUCED if the 1 point case crashes or shows a radius
# that is not a finite positive number of sane size.
import math
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
import os, sys, builtins
_log = open(os.environ["REPRO_LOG"], "w") if os.environ.get("REPRO_LOG") else None


def print(*a, **k):
    builtins.print(*a, **k)
    sys.__stdout__.write(" ".join(str(x) for x in a) + "\n"); sys.__stdout__.flush()
    if _log:
        _log.write(" ".join(str(x) for x in a) + "\n"); _log.flush()


def flush(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()


def radius_shown():
    mw = Gui.getMainWindow()
    for w in mw.findChildren(QtWidgets.QAbstractSpinBox):
        if w.objectName() == "qsbRadius" and w.isVisible():
            return w.property("rawValue") if w.property("rawValue") is not None else w.text()
    return None


res = "NOT_REPRODUCED"
try:
    Gui.activateWorkbench("TechDrawWorkbench")
    doc = App.newDocument("T")
    box = doc.addObject("Part::Box", "Box")
    page = doc.addObject("TechDraw::DrawPage", "Page")
    view = doc.addObject("TechDraw::DrawViewPart", "View")
    page.addView(view)
    view.Source = [box]
    view.Direction = (0, 0, 1)
    doc.recompute(); flush(500)
    out = {}
    for subs in (["Vertex0"], ["Vertex0", "Vertex1"]):
        Gui.Selection.clearSelection()
        for s in subs:
            Gui.Selection.addSelection(doc.Name, view.Name, s)
        Gui.runCommand("TechDraw_CosmeticCircle"); flush(500)
        r = radius_shown()
        print(len(subs), "point(s): radius shown", r, flush=True)
        out[len(subs)] = r
        Gui.Control.closeDialog(); flush(300)
    r1 = out.get(1)
    try:
        v = float(r1)
    except (TypeError, ValueError):
        v = float("nan")
    if not (math.isfinite(v) and 0 < v < 1e5):
        res = "REPRODUCED: 1 point circle shows radius %r (read past the end of the points)" % (r1,)
    else:
        res = "NOT_REPRODUCED: 1 point circle shows radius %r (value read past the vector still looked sane)" % (r1,)
except Exception as e:
    import traceback; traceback.print_exc(); res = "NOT_REPRODUCED (error: %s)" % e
print(res, flush=True)
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
