# Issue 17959: resetEdit() while Sketcher_Dimension is active crashes (access violation). Run with GUI FreeCAD; a crash (signal) = REPRODUCED.
import FreeCAD as App, FreeCADGui as Gui, Part, sys
_log = open('/tmp/b41_17959.log', 'w')
def print(*a, **k):
    _log.write(' '.join(str(x) for x in a) + '\n'); _log.flush()
from PySide import QtCore
def run():
    try:
        doc = App.newDocument("t")
        s = doc.addObject("Sketcher::SketchObject", "Sketch")
        s.addGeometry(Part.LineSegment(App.Vector(0,0,0), App.Vector(10,0,0)))
        doc.recompute()
        Gui.ActiveDocument.setEdit(s)
        QtCore.QCoreApplication.processEvents()
        Gui.runCommand('Sketcher_Dimension', 0)
        QtCore.QCoreApplication.processEvents()
        print("STEP dimension active", flush=True)
        Gui.ActiveDocument.resetEdit()
        QtCore.QCoreApplication.processEvents()
        print("STEP resetEdit ok", flush=True)
        for i in range(20): QtCore.QCoreApplication.processEvents()
        # second variant: save after
        Gui.ActiveDocument.setEdit(s); QtCore.QCoreApplication.processEvents()
        Gui.runCommand('Sketcher_Dimension', 0); QtCore.QCoreApplication.processEvents()
        doc.saveAs("/tmp/b41_17959.FCStd"); QtCore.QCoreApplication.processEvents()
        Gui.ActiveDocument.resetEdit(); QtCore.QCoreApplication.processEvents()
        App.closeDocument("t"); QtCore.QCoreApplication.processEvents()
        print("NOT_REPRODUCED: no crash after resetEdit with Sketcher_Dimension active", flush=True)
    except Exception as e:
        import traceback; print(traceback.format_exc()); print("ERROR", e, flush=True)
    import os; os._exit(0)
QtCore.QTimer.singleShot(1500, run)
