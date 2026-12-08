# Issue 16525: DAG View draws all items on top of each other when the document graph has a cycle.
# Run with GUI FreeCAD. Compares item rows for an acyclic doc vs a doc with a link cycle.
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets
_log = open('/tmp/b41_16525.log', 'w')
def print(*a, **k):
    _log.write(' '.join(str(x) for x in a) + '\n'); _log.flush()
def pump(n=30):
    for i in range(n): QtCore.QCoreApplication.processEvents()
def rows():
    dock = Gui.getMainWindow().findChild(QtWidgets.QDockWidget, "DAG View")
    if dock is None: return None
    v = dock.findChild(QtWidgets.QGraphicsView)
    if v is None or v.scene() is None: return None
    its = v.scene().items()
    print("  items:", len(its), sorted(set(type(it).__name__ for it in its)))
    ys = sorted(set(round(it.sceneBoundingRect().center().y(), 1) for it in its
                    if isinstance(it, (QtWidgets.QGraphicsTextItem, QtWidgets.QGraphicsSimpleTextItem, QtWidgets.QGraphicsPixmapItem))))
    return ys
def run():
    try:
        App.ParamGet("User parameter:BaseApp/Preferences/DockWindows/DAGView").SetBool("Enabled", True)
        pump()
        res = {}
        for cyc in (False, True):
            doc = App.newDocument("c%d" % cyc)
            objs = []
            for i in range(5):
                o = doc.addObject("App::FeaturePython", "F%d" % i); o.addProperty("App::PropertyLink", "L")
                objs.append(o)
            for i in range(4): objs[i].L = objs[i + 1]
            if cyc: objs[4].L = objs[0]
            pump(); Gui.Selection.clearSelection(); Gui.Selection.addSelection(objs[0]); pump(60)
            r = rows(); res[cyc] = r
            print("cyclic" if cyc else "acyclic", "text item rows:", r)
        if res[False] is None:
            print("ERROR: DAG view not found")
        elif res[True] is not None and len(res[True]) <= 1 < len(res[False]):
            print("REPRODUCED: cyclic graph puts every DAG item on one row")
        else:
            print("NOT_REPRODUCED")
    except Exception:
        import traceback; print(traceback.format_exc())
    import os; os._exit(0)
QtCore.QTimer.singleShot(1500, run)
