# Issue 34537 (PR 34667): two documents that link to each other in a cycle; a right click on a
# document in the tree ends FreeCAD (TreeWidget::contextMenuEvent calls getDependentDocuments(true),
# which throws on the cycle). GUI (xvfb). Log: /tmp/tq-p000/r/34537.log; a crash leaves no result line.
import os, tempfile, traceback
os.makedirs("/tmp/tq-p000/r", exist_ok=True)
log = open("/tmp/tq-p000/r/34537.log", "w")
def out(*a):
    print(*a); print(*a, file=log); log.flush()
import FreeCAD, FreeCADGui
from PySide import QtCore, QtGui
def events(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
try:
    d = tempfile.mkdtemp()
    doc = FreeCAD.newDocument("TestDoc"); other = FreeCAD.newDocument("TestDocOther")
    doc.saveAs(os.path.join(d, "TestDoc.FCStd")); other.saveAs(os.path.join(d, "TestDocOther.FCStd"))
    t = doc.addObject("App::DocumentObjectGroup", "Target"); ot = other.addObject("App::DocumentObjectGroup", "Target")
    doc.addObject("App::Link", "Link").LinkedObject = ot
    other.addObject("App::Link", "Link").LinkedObject = t
    try:
        doc.getDependentDocuments(True); out("no exception for the sorted list")
    except Exception as e:
        out("sorted getDependentDocuments raises:", type(e).__name__, e)
    events(500)
    mw = FreeCADGui.getMainWindow()
    tree = None
    for tw in mw.findChildren(QtGui.QTreeWidget):
        if tw.metaObject().className() == "Gui::TreeWidget" and tw.isVisible():
            tree = tw; break
    if tree is None:
        tree = mw.findChildren(QtGui.QTreeWidget)[0]
    model = tree.model()
    rows = [model.index(r, 0) for r in range(model.rowCount()) if model.index(r, 0).data() == doc.Label]
    out("tree rows for the document:", len(rows))
    tree.scrollTo(rows[0]); pos = tree.visualRect(rows[0]).center()
    actions = []
    def close_menu():
        m = QtGui.QApplication.activePopupWidget()
        if m is not None:
            actions.extend(a.text() for a in m.actions()); m.close()
    QtCore.QTimer.singleShot(300, close_menu)
    out("sending the context menu event")
    ev = QtGui.QContextMenuEvent(QtGui.QContextMenuEvent.Reason.Keyboard, pos, tree.viewport().mapToGlobal(pos))
    QtGui.QApplication.sendEvent(tree.viewport(), ev)
    if actions:
        out("NOT_REPRODUCED: the context menu opened with %d actions" % len(actions))
    else:
        out("REPRODUCED: no context menu (event handler failed)")
except Exception:
    traceback.print_exc(file=log); out("UNCLEAR: exception in the script")
log.flush(); os._exit(0)
