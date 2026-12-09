# Issue 30009 (GUI, run under xvfb): clearing the Selection View search text must show the selection again.
import os, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
LOG = open(os.environ.get("TRIAGE_PILOT", ".") + "/repro/issue_30009.log", "w")
def log(*a):
    LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
def items(lw):
    return [lw.item(i).text() for i in range(lw.count())]
def run():
    try:
        d = App.newDocument("T")
        for n in ("Alpha", "Beta", "Gamma"):
            d.addObject("Part::Box", n)
        d.recompute()
        mw = Gui.getMainWindow()
        log("docks:", [(w.objectName(), w.windowTitle()) for w in mw.findChildren(QtWidgets.QDockWidget)])
        docks = [w for w in mw.findChildren(QtWidgets.QDockWidget) if w.objectName() in ("Std_SelectionView", "Selection view")]
        dock = docks[0]
        dock.show()
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(d.Name, "Alpha")
        Gui.Selection.addSelection(d.Name, "Beta")
        QtWidgets.QApplication.processEvents()
        box = dock.findChildren(QtWidgets.QLineEdit)[0]
        lw = [l for l in dock.findChildren(QtWidgets.QListWidget)][0]
        log("selected  :", items(lw))
        box.setText("gam"); QtWidgets.QApplication.processEvents()
        log("search gam:", items(lw))
        box.clear(); QtWidgets.QApplication.processEvents()
        after = items(lw)
        log("cleared   :", after)
        ok = len(after) == 2 and all(("Alpha" in t or "Beta" in t) for t in after)
        log("NOT_REPRODUCED: list restored" if ok else "REPRODUCED: after clearing the search the list still shows the filtered result")
    except Exception as e:
        log("ERROR", repr(e))
    os._exit(0)
QtCore.QTimer.singleShot(3000, run)
