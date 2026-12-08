# Issue 20046: a link to an object in another file that has been moved shows an empty
# LinkedObject in the property editor; the reference (file + object name) is kept in the
# document but not shown, so the user cannot see what to fix. Run in the GUI (xvfb).
import os, sys, tempfile, shutil, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
out = []
def log(x):
    out.append(x); open("/tmp/b30_out.txt", "a").write(x + "\n")
def pump(n=20):
    for _ in range(n):
        Gui.updateGui(); QtCore.QThread.msleep(20)
def find(model, name, parent=QtCore.QModelIndex()):
    for row in range(model.rowCount(parent)):
        label = model.index(row, 0, parent)
        if model.data(label, QtCore.Qt.DisplayRole) == name:
            return model.index(row, 1, parent)
        idx = find(model, name, label)
        if idx.isValid():
            return idx
    return QtCore.QModelIndex()
def go():
    try:
        T = tempfile.mkdtemp()
        d1 = App.newDocument("one"); d1.addObject("PartDesign::Body", "Body"); d1.saveAs(os.path.join(T, "one.FCStd"))
        m = App.newDocument("Main"); m.saveAs(os.path.join(T, "Main.FCStd"))
        l = m.addObject("App::Link", "Link"); l.LinkedObject = d1.Body
        m.save(); App.closeDocument("Main"); App.closeDocument("one")
        os.mkdir(os.path.join(T, "sub")); shutil.move(os.path.join(T, "one.FCStd"), os.path.join(T, "sub", "one.FCStd"))
        m = App.openDocument(os.path.join(T, "Main.FCStd")); m.recompute(); pump()
        l = m.getObject("Link")
        log("LinkedObject from Python: %s" % l.LinkedObject)
        Gui.Selection.clearSelection(); Gui.Selection.addSelection(l); pump(40)
        shown = None
        for tree in Gui.getMainWindow().findChildren(QtWidgets.QTreeView, "propertyEditorData"):
            tree.expandAll(); pump(5)
            idx = find(tree.model(), "Linked Object")
            if idx.isValid():
                shown = tree.model().data(idx, QtCore.Qt.DisplayRole)
                break
        log("property editor shows Linked Object = %r" % shown)
        shutil.rmtree(T)
        if shown is None:
            log("ERROR: Linked Object row not found in the property editor")
        elif not shown:
            log("REPRODUCED: the broken link shows an empty Linked Object in the property editor")
        elif "one.FCStd" in shown and "Body" in shown:
            log("NOT_REPRODUCED: the property editor shows the kept reference")
        else:
            log("REPRODUCED: the property editor shows %r, not the reference" % shown)
    except Exception:
        log("ERROR " + traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(2500, go)
