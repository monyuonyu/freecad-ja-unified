# Issue 28953 (GUI, xvfb): starting PartDesign_AdditivePipe with only the profile selected
# reports "Additive pipe: No spine linked" before the user has had a chance to pick the path.
import os, FreeCAD as App, FreeCADGui as Gui, Part, Sketcher
from PySide import QtCore, QtWidgets
LOG = open("/home/shota/upstream-prep/issue-pilot/repro/issue_28953.log", "w")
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
        Gui.runCommand("PartDesign_AdditivePipe")
        for _ in range(20):
            QtWidgets.QApplication.processEvents()
        pipes = [o for o in d.Objects if o.TypeId == "PartDesign::AdditivePipe"]
        p = pipes[0]
        log("pipe state:", p.State, "status:", p.getStatusString())
        if "Invalid" in p.State and "spine" in p.getStatusString().lower():
            log("REPRODUCED: new pipe is already in error: " + p.getStatusString())
        else:
            log("NOT_REPRODUCED")
    except Exception:
        import traceback; log("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(3000, run)
