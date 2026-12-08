# Issue 17864: refusing to edit a datum of a conflicting sketch leaves the transaction open -> Undo broken.
# Run in the GUI (FreeCAD, not FreeCADCmd).
import FreeCAD as App, FreeCADGui as Gui, Part, Sketcher
from PySide import QtCore, QtGui
def flush(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()
def close_modals():
    w = QtGui.QApplication.activeModalWidget()
    if w: print("closing modal:", type(w).__name__, flush=True); w.close()
t = QtCore.QTimer(); t.timeout.connect(close_modals); t.start(300)
res = "NOT_REPRODUCED: no transaction left open"
try:
    Gui.activateWorkbench("SketcherWorkbench")
    doc = App.newDocument("T")
    sk = doc.addObject("Sketcher::SketchObject", "Sketch")
    sk.addGeometry(Part.LineSegment(App.Vector(0, 0, 0), App.Vector(10, 0, 0)))
    sk.addConstraint(Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 10.0))
    sk.addConstraint(Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 20.0))
    doc.recompute()
    Gui.getDocument(doc.Name).setEdit(sk.Name); flush(300)
    sk.solve()
    print("conflicting:", sk.ConflictingConstraints, "active transaction before:", App.getActiveTransaction(), flush=True)
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(doc.Name, sk.Name, "Constraint1")
    Gui.runCommand("Sketcher_ChangeDimensionConstraint"); flush(500)
    tr = App.getActiveTransaction()
    print("active transaction after refused edit:", tr, flush=True)
    if tr:
        res = "REPRODUCED: transaction %r stays open after the datum edit was refused" % (tr,)
    Gui.ActiveDocument.resetEdit(); flush(200)
except Exception as e:
    import traceback; traceback.print_exc(); res = "NOT_REPRODUCED (error: %s)" % e
print(res, flush=True)
App.closeDocument("T") if "T" in App.listDocuments() else None
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
