# Issue 7342 (GUI, xvfb): a PartDesign ShapeBinder colours its referenced edges magenta while its task
# panel is in reference mode. If the Support is then cleared (or changed) in the panel, the magenta
# colour stays on the referenced object for good. Checks the LineColorArray of the Pad after
# clearing the Support in the ShapeBinder task panel.
import os, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
def out(*a):
    os.write(1, (" ".join(map(str, a)) + "\n").encode())
def magenta(vo):
    return any(abs(c[0] - 1) < 1e-6 and abs(c[1]) < 1e-6 and abs(c[2] - 1) < 1e-6 for c in vo.LineColorArray)
def run():
    try:
        import Part
        doc = App.newDocument("R7342")
        body = doc.addObject("PartDesign::Body", "Body")
        Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", body)
        sk = body.newObject("Sketcher::SketchObject", "Sketch")
        sk.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]
        sk.MapMode = "FlatFace"
        pts = [App.Vector(0,0,0), App.Vector(10,0,0), App.Vector(10,10,0), App.Vector(0,10,0)]
        for i in range(4):
            sk.addGeometry(Part.LineSegment(pts[i], pts[(i+1) % 4]))
        pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 5
        doc.recompute()
        binder = body.newObject("PartDesign::ShapeBinder", "ShapeBinder")
        binder.Support = [(pad, ["Edge1"])]
        doc.recompute(); Gui.updateGui()
        Gui.ActiveDocument.setEdit(binder.Name); Gui.updateGui()
        QtCore.QThread.msleep(300); Gui.updateGui()
        mw = Gui.getMainWindow()
        add = [b for b in mw.findChildren(QtWidgets.QToolButton, "buttonRefAdd") if b.isVisible()]
        edit = [e for e in mw.findChildren(QtWidgets.QLineEdit, "baseEdit") if e.isVisible()]
        if not add or not edit:
            out("ERROR task panel widgets not found"); os._exit(0)
        add[0].click(); Gui.updateGui()
        on = magenta(pad.ViewObject)
        add[0].click(); Gui.updateGui()  # leave selection mode again
        edit[0].clear(); Gui.updateGui()
        after = magenta(pad.ViewObject)
        Gui.Control.closeDialog(); Gui.updateGui()
        if Gui.ActiveDocument.getInEdit():
            Gui.ActiveDocument.resetEdit()
        Gui.updateGui()
        final = magenta(pad.ViewObject)
        out("highlighted:", on, "after clearing Support:", after, "after closing:", final,
            "Support:", binder.Support)
        if not on:
            out("ERROR highlight did not happen")
        else:
            out("REPRODUCED" if final else "NOT_REPRODUCED")
    except Exception:
        import traceback; out("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(2000, run)
