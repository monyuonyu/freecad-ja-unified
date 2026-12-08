# Issue 15819: an active App::Part loses its tree background colour after Std_TransformManip
# (setEdit(obj, 1) then resetEdit). GUI only; run with the FreeCAD GUI under xvfb.
# Output goes to /tmp/b42/15819.log
import sys, os, traceback
log = open("/tmp/b42/15819.log", "w")
def out(*a): print(*a, file=log); log.flush()
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
def events(ms=200):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()
def run():
    doc = App.newDocument("T15819")
    part = doc.addObject("App::Part", "Part"); doc.recompute(); events(300)
    trees = [t for t in Gui.getMainWindow().findChildren(QtWidgets.QTreeWidget) if t.inherits("Gui::TreeWidget")]
    def bgs():
        r = []
        for t in trees:
            for it in t.findItems(part.Label, QtCore.Qt.MatchExactly | QtCore.Qt.MatchRecursive, 0):
                b = it.background(0); r.append(None if b.style() == QtCore.Qt.NoBrush else hex(b.color().rgba()))
        return r
    view = Gui.getDocument(doc.Name).ActiveView
    view.setActiveObject("part", part); events(300)
    before = bgs(); out("active part background before:", before)
    gdoc = Gui.getDocument(doc.Name)
    gdoc.setEdit(part, 1); events(300); out("in edit:", gdoc.getInEdit() is not None)
    gdoc.resetEdit(); events(300)
    after = bgs(); out("after transform/resetEdit:", after, "still active:", view.getActiveObject("part") == part)
    if before and None not in before and after != before:
        out("REPRODUCED: active Part lost its tree background after Transform")
    elif not before or None in before:
        out("UNCLEAR: no background even before")
    else:
        out("NOT_REPRODUCED")
try:
    run()
except Exception:
    traceback.print_exc(file=log)
log.flush()
os._exit(0)
