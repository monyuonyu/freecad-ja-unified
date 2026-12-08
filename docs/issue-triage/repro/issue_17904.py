# Issue 17904: a Body inside an App::Part of document A, brought into document B by an App::Link,
# cannot be activated in B's view until the link is expanded in the tree once.
# GUI only (xvfb). Output goes to /tmp/b42/17904.log
import os, traceback, tempfile
log = open("/tmp/b42/17904.log", "w")
def out(*a): print(*a, file=log); log.flush()
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
def events(ms=200):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
def run():
    d = tempfile.mkdtemp()
    A = App.newDocument("PartDoc"); part = A.addObject("App::Part", "Part"); body = A.addObject("PartDesign::Body", "Body"); part.addObject(body)
    A.recompute(); A.saveAs(os.path.join(d, "PartDoc.FCStd"))
    B = App.newDocument("Asm"); B.saveAs(os.path.join(d, "Asm.FCStd"))
    link = B.addObject("App::Link", "Link"); link.LinkedObject = part; B.recompute()
    App.setActiveDocument(B.Name); Gui.getDocument(B.Name).ActiveView; events(400)
    view = Gui.getDocument(B.Name).ActiveView
    trees = [t for t in Gui.getMainWindow().findChildren(QtWidgets.QTreeWidget) if t.inherits("Gui::TreeWidget")]
    def body_items_bold():
        r = []
        for t in trees:
            for it in t.findItems(body.Label, QtCore.Qt.MatchExactly | QtCore.Qt.MatchRecursive, 0):
                r.append(it.font(0).bold())
        return r
    results = {}
    for label, args in (("no parent", (body,)), ("with parent path", (link, "Body."))):
        view.setActiveObject("pdbody", None); events(200)
        view.setActiveObject("pdbody", *args); events(400)
        act = view.getActiveObject("pdbody")
        bold = body_items_bold()
        out("%s: getActiveObject=%s tree items for Body (bold?)=%s" % (label, act.Name if act else None, bold))
        results[label] = (act == body, any(bold))
    view.setActiveObject("pdbody", None); events(200)
    # control: expand the link once by hand, collapse, then activate again
    for t in trees:
        for it in t.findItems(link.Label, QtCore.Qt.MatchExactly | QtCore.Qt.MatchRecursive, 0):
            t.expandItem(it); events(200); t.collapseItem(it)
    events(300)
    view.setActiveObject("pdbody", link, "Body."); events(400)
    act = view.getActiveObject("pdbody")
    out("after manual expand: getActiveObject=%s bold=%s" % (act.Name if act else None, body_items_bold()))
    ctrl = (act == body, any(body_items_bold()))
    if (not all(results["with parent path"]) or not all(results["no parent"])) and all(ctrl):
        out("REPRODUCED: activation incomplete before expanding the link", results, "control", ctrl)
    elif all(all(v) for v in results.values()):
        out("NOT_REPRODUCED", results)
    else:
        out("UNCLEAR", results, "control", ctrl)
try:
    run()
except Exception:
    traceback.print_exc(file=log)
log.flush(); os._exit(0)
