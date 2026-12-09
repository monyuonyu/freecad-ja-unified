# Issue 34086: a Chamfer (and Fillet) with UseAllEdges and a broken edge reference ("Invalid edge
# link: ?Edge33") cannot be edited: double click does not open the task panel. Run in the GUI (xvfb):
# box, chamfer/fillet with UseAllEdges and Base = an edge that does not exist, then setEdit.
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
OUT = "/tmp/issue_34086_out.txt"
def out(s):
    open(OUT, "a").write(s + "\n")
    print(s)
def events(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()
try:
    Gui.activateWorkbench("PartDesignWorkbench")
    App.ParamGet("User parameter:BaseApp/Preferences/Gui/Gizmos").SetBool("EnableGizmos", True)
    doc = App.newDocument("C")
    body = doc.addObject("PartDesign::Body", "Body")
    box = body.newObject("PartDesign::AdditiveBox", "Box")
    doc.recompute()
    failed = []
    for kind, size in (("Chamfer", "Size"), ("Fillet", "Radius")):
        f = body.newObject("PartDesign::" + kind, kind)
        f.Base = (box, ["Edge33"])
        f.UseAllEdges = True
        setattr(f, size, 0.5)
        doc.recompute()
        out("%s state %s valid %s" % (kind, f.State, f.isValid()))
        try:
            ok = Gui.getDocument(doc.Name).setEdit(f.Name)
        except Exception as e:
            ok = False
            out("%s setEdit raised %s" % (kind, e))
        events(500)
        inEdit = Gui.getDocument(doc.Name).getInEdit()
        out("%s setEdit %s in edit %s dialog %s" % (kind, ok, inEdit is not None, Gui.Control.activeDialog()))
        if not (inEdit is not None and Gui.Control.activeDialog()):
            failed.append(kind)
        if inEdit is not None:
            Gui.getDocument(doc.Name).resetEdit()
        if Gui.Control.activeDialog():
            Gui.Control.closeDialog()
        events(200)
        body.removeObject(f); doc.removeObject(f.Name); doc.recompute()
    if failed:
        out("REPRODUCED cannot edit %s with a broken edge reference" % failed)
    else:
        out("NOT_REPRODUCED both open their task panel")
except Exception:
    out("ERROR " + traceback.format_exc())
os._exit(0)
