# Issue 29827 (GUI, xvfb): redo the reporter's workflow on our build.
# Body002 (inside Part004, which is moved) is active; pick a face of the outside rail and make a new sketch.
import os, glob, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
LOG = open(os.environ.get("TRIAGE_PILOT", ".") + "/repro/issue_29827_gui.log", "w")
def log(*a):
    LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
def poke():
    # answer whatever dialog shows up: prefer "independent copy" radio / OK
    for w in QtWidgets.QApplication.topLevelWidgets():
        if isinstance(w, QtWidgets.QDialog) and w.isVisible():
            log("dialog:", w.metaObject().className(), w.windowTitle(),
                [b.text() for b in w.findChildren(QtWidgets.QAbstractButton)])
            w.accept()
def run():
    try:
        d = App.openDocument(glob.glob(os.environ.get("TRIAGE_PILOT", ".") + "/data/29827/x/*.FCStd")[0])
        for n in ("Sketch", "CopyPart__Feature404"):
            d.removeObject(n)
        d.recompute()
        Gui.activateWorkbench("PartDesignWorkbench")
        body = d.getObject("Body002")
        Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", body)
        rail = d.getObject("Part__Feature404")
        faces = sorted(range(len(rail.Shape.Faces)), key=lambda i: -rail.Shape.Faces[i].Area)
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(d.Name, rail.Name, "Face%d" % (faces[0] + 1))
        before = set(o.Name for o in d.Objects)
        for t in (1500, 3000, 4500): QtCore.QTimer.singleShot(t, poke)
        Gui.runCommand("PartDesign_NewSketch")
        for _ in range(60):
            QtWidgets.QApplication.processEvents(); QtCore.QThread.msleep(100)
        # task panel: press OK if a task dialog is open
        try:
            Gui.Control.closeDialog()
        except Exception:
            pass
        new = [d.getObject(n) for n in set(o.Name for o in d.Objects) - before]
        log("new objects:", [(o.Name, o.TypeId) for o in new])
        b = [o for o in new if o.TypeId == "PartDesign::ShapeBinder"]
        sk = [o for o in new if o.TypeId == "Sketcher::SketchObject"]
        if b:
            # compare the picked face with the binder's face, both in global coordinates
            # (the first version compared the face with the whole rail: 8.75 mm apart anyway)
            src = rail.Shape.Faces[faces[0]].copy()
            src.transformShape((rail.getGlobalPlacement() * rail.Placement.inverse()).toMatrix())
            s = b[0].Shape.copy()
            s.transformShape((b[0].getGlobalPlacement() * b[0].Placement.inverse()).toMatrix())
            off = max((s.BoundBox.Center - src.BoundBox.Center).Length,
                       abs(s.Area - src.Area))
            log("binder offset from source: %.3f mm, Support=%s TraceSupport=%s" % (off, b[0].Support, b[0].TraceSupport))
            log("REPRODUCED" if off > 1e-3 else "NOT_REPRODUCED")
        else:
            log("NO BINDER MADE (workflow did not run as expected); sketches:", [(o.Name, o.AttachmentSupport) for o in sk])
    except Exception:
        import traceback; log("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(3000, run)
