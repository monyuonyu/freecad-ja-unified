# Issue 28953 (GUI, xvfb): starting PartDesign_AdditivePipe with only the profile selected
# reports "Additive pipe: No spine linked" before the user has had a chance to pick the path.
# Looks at the report view (the message is the complaint); the new pipe itself stays invalid until
# a path is picked, which is expected (the same as a helix with default values).
import os, FreeCAD as App, FreeCADGui as Gui, Part, Sketcher
from PySide import QtCore, QtWidgets
LOG = open(os.environ.get("TRIAGE_PILOT", ".") + "/repro/issue_28953.log", "w")
def log(*a):
    LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
def run():
    try:
        d = App.newDocument("T")
        Gui.activateWorkbench("PartDesignWorkbench")
        b = d.addObject("PartDesign::Body", "Body")
        Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", b)
        sk = b.newObject("Sketcher::SketchObject", "Profile")
        sk.AttachmentSupport = [(d.getObject("XY_Plane"), "")] if d.getObject("XY_Plane") else [(b.Origin.OriginFeatures[3], "")]
        sk.MapMode = "FlatFace"
        sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 2))
        d.recompute()
        Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, sk.Name)
        report = Gui.getMainWindow().findChild(QtWidgets.QTextEdit, "Report view")
        report.clear()
        Gui.runCommand("PartDesign_AdditivePipe")
        for _ in range(20):
            QtWidgets.QApplication.processEvents()
        pipes = [o for o in d.Objects if o.TypeId == "PartDesign::AdditivePipe"]
        p = pipes[0]
        log("pipe state:", p.State, "status:", p.getStatusString())
        text = report.toPlainText()
        log("report view:", repr(text[-300:]))
        if "No spine linked" in text:
            log("REPRODUCED: the report view says: No spine linked")
        else:
            log("NOT_REPRODUCED: no message before the path is picked")
    except Exception:
        import traceback; log("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(3000, run)
