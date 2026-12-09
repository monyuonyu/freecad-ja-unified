# Issue 29180: in the task panel of a PartDesign dress-up feature (chamfer/fillet), picking an
# edge in the reference list and pressing Delete deletes the whole body instead of removing
# the edge from the list (right click > Remove works). Run in the GUI (xvfb): a box with a
# chamfer on 2 edges, edit the chamfer, click the first row of the list, (if the click did not
# select anything in 3D, also select an edge of the body), press Delete with the list focused.
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
from PySide6.QtTest import QTest
OUT = "/tmp/issue_29180_out.txt"
def out(s):
    open(OUT, "a").write(s + "\n")
def events(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()
try:
    Gui.activateWorkbench("PartDesignWorkbench")
    doc = App.newDocument("C")
    body = doc.addObject("PartDesign::Body", "Body")
    box = body.newObject("PartDesign::AdditiveBox", "Box")
    doc.recompute()
    ch = body.newObject("PartDesign::Chamfer", "Chamfer")
    ch.Base = (box, ["Edge1", "Edge2"])
    ch.Size = 1
    doc.recompute()
    mw = Gui.getMainWindow(); mw.show(); mw.activateWindow(); mw.raise_()
    mw.windowHandle().requestActivate(); QTest.qWaitForWindowActive(mw.windowHandle(), 3000)
    events(500)
    Gui.ActiveDocument.setEdit(ch.Name); events(1000)
    lists = [w for w in mw.findChildren(QtWidgets.QListWidget) if w.isVisible() and w.count() == 2]
    out("visible reference lists: %d" % len(lists))
    lw = lists[0]
    rect = lw.visualItemRect(lw.item(0))
    QTest.mouseClick(lw.viewport(), QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, rect.center()); events(500)
    out("selection after click: %s" % [(s.ObjectName, s.SubElementNames) for s in Gui.Selection.getSelectionEx("", 0)])
    # the reporter's view: an edge of the body is also selected in the 3D view (as after picking it)
    if not Gui.Selection.getSelectionEx("", 0):
        Gui.Selection.addSelection(doc.Name, "Body", "Chamfer.Edge1")
        lw.setFocus(); events(300)
        out("3D selection added: %s" % [(s.ObjectName, s.SubElementNames) for s in Gui.Selection.getSelectionEx("", 0)])
    out("focus: %s" % (QtWidgets.QApplication.focusWidget() and QtWidgets.QApplication.focusWidget().metaObject().className()))
    QTest.keyClick(QtWidgets.QApplication.focusWidget() or lw, QtCore.Qt.Key_Delete); events(1000)
    count_after_key = lw.count()
    out("list rows after Delete key: %d" % count_after_key)
    names = [o.Name for o in doc.Objects]
    alive = "Body" in names and "Chamfer" in names
    refs = ch.Base[1] if alive and ch.Base else None
    out("objects after Delete: %s; chamfer refs: %s" % (names, refs))
    # control: the context menu action "Remove" on the remaining selection
    acts = [a for a in lw.actions() if a.text().replace("&", "") == "Remove"]
    if alive and acts:
        lw.setCurrentRow(0); events(200); acts[0].trigger(); events(500)
        out("control: rows after context menu Remove: %d, chamfer refs: %s" % (lw.count(), ch.Base[1] if ch.Base else None))
    if not alive:
        out("REPRODUCED: Delete in the dress-up reference list deleted objects (%s left)" % names)
    elif count_after_key == 1:
        out("NOT_REPRODUCED: Delete removed one edge from the list and kept the body")
    else:
        out("NOT_REPRODUCED: the body was kept (the Delete key did not remove the row either: %d rows)" % count_after_key)
    Gui.ActiveDocument.resetEdit()
except Exception:
    out("ERROR " + traceback.format_exc())
os._exit(0)
