# Issue 28005 (GUI, xvfb): creating a datum plane on a face and pressing OK in the attachment task
# leaves the new plane marked as needing recompute (touched). Checks PartDesign_Plane in a Body
# (face of a Pad) and the core Std datum plane on a Part::Box face, after accepting each task.
import os, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
def out(*a):
    os.write(1, (" ".join(map(str, a)) + "\n").encode())
def accept_task():
    dlg = Gui.Control.activeDialog()
    for w in Gui.getMainWindow().findChildren(QtWidgets.QDialogButtonBox):
        b = w.button(QtWidgets.QDialogButtonBox.Ok)
        if b and b.isVisible() and b.isEnabled():
            b.click(); Gui.updateGui(); return True
    return False
def run():
    try:
        import Part, Sketcher
        doc = App.newDocument("R28005")
        body = doc.addObject("PartDesign::Body", "Body")
        Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", body)
        sk = body.newObject("Sketcher::SketchObject", "Sketch")
        sk.AttachmentSupport = [(doc.getObject("XY_Plane") or body.Origin.OriginFeatures[3], "")]
        sk.MapMode = "FlatFace"
        pts = [App.Vector(0,0,0), App.Vector(10,0,0), App.Vector(10,10,0), App.Vector(0,10,0)]
        for i in range(4):
            sk.addGeometry(Part.LineSegment(pts[i], pts[(i+1) % 4]))
        pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 5
        box = doc.addObject("Part::Box", "Box"); box.Placement.Base = App.Vector(50, 0, 0)
        doc.recompute(); Gui.updateGui()
        results = []
        for cmd, obj in (("PartDesign_Plane", pad), ("Std_DatumPlane", box)):
            before = set(o.Name for o in doc.Objects)
            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(doc.Name, obj.Name, "Face6")
            if cmd not in Gui.listCommands():
                out(cmd, "not available"); continue
            Gui.runCommand(cmd); Gui.updateGui()
            QtCore.QThread.msleep(300); Gui.updateGui()
            ok = accept_task(); Gui.updateGui()
            new = [doc.getObject(n) for n in set(o.Name for o in doc.Objects) - before]
            planes = [o for o in new if "Plane" in o.TypeId]
            for p in planes:
                out(cmd, "accepted:", ok, p.Name, p.TypeId, "State:", p.State, "MapMode:", p.MapMode, "Support:", p.AttachmentSupport)
                results.append("Touched" in p.State)
            Gui.Control.closeDialog(); Gui.updateGui()
        if not results:
            out("ERROR no plane created")
        else:
            out("REPRODUCED" if any(results) else "NOT_REPRODUCED", results)
    except Exception:
        import traceback; out("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(2000, run)
