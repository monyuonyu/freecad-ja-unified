# Issue 29994 (GUI, xvfb): a Python selection observer added AFTER opening two documents
# must see selections in both documents.
import os, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
LOG = open(os.environ.get("TRIAGE_PILOT", ".") + "/repro/issue_29994.log", "w")
def log(*a):
    LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
seen = []
class Obs:
    def addSelection(self, doc, obj, sub, pnt):
        seen.append((doc, obj))
def run():
    try:
        d1 = App.newDocument("DocA"); d1.addObject("Part::Box", "BoxA"); d1.recompute()
        d2 = App.newDocument("DocB"); d2.addObject("Part::Box", "BoxB"); d2.recompute()
        QtWidgets.QApplication.processEvents()
        o = Obs(); Gui.Selection.addObserver(o)
        for d, n in ((d1, "BoxA"), (d2, "BoxB")):
            Gui.getDocument(d.Name).activeView()  # make sure views exist
            App.setActiveDocument(d.Name); Gui.activeDocument()
            QtWidgets.QApplication.processEvents()
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(d.Name, n)
            QtWidgets.QApplication.processEvents()
        log("observer saw:", seen)
        docs = {x[0] for x in seen}
        log("NOT_REPRODUCED: observer saw both documents" if docs >= {"DocA", "DocB"} else "REPRODUCED: observer missed a document")
    except Exception as e:
        log("ERROR", repr(e))
    os._exit(0)
QtCore.QTimer.singleShot(3000, run)
