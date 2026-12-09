# Issue 24802: after copying a Body (Std_Copy, Ctrl+C) Paste stays greyed out and Ctrl+V does nothing.
# GUI only; run with the FreeCAD GUI under xvfb. Builds Body > Sketch (rectangle) > Pad, selects the
# Body, runs Std_Copy (the dependency dialog is accepted by a timer), then checks whether Std_Paste is
# active and whether Std_Paste adds a second Body. Output goes to stdout and /tmp/issue_24802.log
import sys, os, traceback
log = open("/tmp/issue_24802.log", "w")
def out(*a):
    s = " ".join(str(x) for x in a)
    print(s, file=log); log.flush()
    print(s, file=sys.__stdout__); sys.__stdout__.flush()
import FreeCAD as App, FreeCADGui as Gui, Part, Sketcher
from PySide import QtCore, QtWidgets
def events(ms=200):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()
def accept_dialogs():
    for w in QtWidgets.QApplication.topLevelWidgets():
        if isinstance(w, QtWidgets.QDialog) and w.isVisible():
            out("accepting dialog:", w.metaObject().className(), w.windowTitle())
            w.accept()
def run():
    Gui.activateWorkbench("PartDesignWorkbench")
    doc = App.newDocument("T24802")
    body = doc.addObject("PartDesign::Body", "Body")
    sk = body.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]  # XY plane
    sk.MapMode = "FlatFace"
    V = App.Vector
    pts = [V(0, 0, 0), V(10, 0, 0), V(10, 5, 0), V(0, 5, 0)]
    for i in range(4):
        sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
    pad = body.newObject("PartDesign::Pad", "Pad")
    pad.Profile = sk; pad.Length = 3
    doc.recompute(); events(300)
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(doc.Name, body.Name)
    events(200)
    QtCore.QTimer.singleShot(800, accept_dialogs)
    Gui.runCommand("Std_Copy", 0)
    events(500)
    cb = QtWidgets.QApplication.clipboard().mimeData()
    fmts = list(cb.formats()) if cb else []
    out("clipboard formats:", fmts)
    Gui.Selection.clearSelection()
    events(200)
    cmd = Gui.Command.get("Std_Paste")
    active = cmd.isActive()
    out("Std_Paste active:", active)
    nbodies_before = len([o for o in doc.Objects if o.isDerivedFrom("PartDesign::Body")])
    Gui.runCommand("Std_Paste", 0)
    events(500)
    doc.recompute()
    nbodies_after = len([o for o in doc.Objects if o.isDerivedFrom("PartDesign::Body")])
    out("bodies before/after paste:", nbodies_before, nbodies_after)
    if not active or nbodies_after <= nbodies_before:
        out("REPRODUCED: paste unavailable or did nothing after copying a Body")
    else:
        out("NOT_REPRODUCED: Std_Paste active and pasted a second Body")
try:
    run()
except Exception:
    traceback.print_exc(file=log)
    out("ERROR", traceback.format_exc())
log.flush()
os._exit(0)
