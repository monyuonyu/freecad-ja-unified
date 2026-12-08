# Issue 34533 (PR 34535): a PartDesign datum plane attached to a face of ANOTHER body, accepted with
# "make dependent copy" leaves the datum invalid, "make independent copy" ends FreeCAD
# (TaskDlgDatumParameters::accept passes "Pad.Face3" picked on the body to makeCopy). GUI (xvfb).
# Log: /tmp/tq-p000/r/34533.log (a crash leaves the log without a result line).
import os, traceback
os.makedirs("/tmp/tq-p000/r", exist_ok=True)
log = open("/tmp/tq-p000/r/34533.log", "w")
def out(*a):
    print(*a); print(*a, file=log); log.flush()
import FreeCAD as App, FreeCADGui as Gui, Part
from PySide import QtCore, QtGui

def attach(doc, body, support, option):
    datum = body.newObject("PartDesign::Plane", "DatumPlane")
    datum.AttachmentSupport = support
    datum.MapMode = "FlatFace"
    doc.recompute()
    def dismiss():
        d = QtGui.QApplication.activeModalWidget()
        if isinstance(d, QtGui.QMessageBox):
            QtCore.QTimer.singleShot(0, d, QtCore.SLOT("accept()"))
    def choose():
        d = QtGui.QApplication.activeModalWidget()
        if d is not None:
            b = d.findChild(QtGui.QRadioButton, option)
            if b is not None:
                b.setChecked(True)
            QtCore.QTimer.singleShot(0, d, QtCore.SLOT("accept()"))
            QtCore.QTimer.singleShot(500, dismiss)
    Gui.getDocument(doc.Name).setEdit(datum.Name)
    QtCore.QTimer.singleShot(500, choose)
    Gui.Control.activeTaskDialog().accept()
    doc.recompute()
    return datum

def case(option):
    doc = App.newDocument("D34533")
    other = doc.addObject("PartDesign::Body", "Other")
    sk = other.newObject("Sketcher::SketchObject", "Sketch")
    sk.AttachmentSupport = [(other.Origin.OriginFeatures[3], "")]
    sk.MapMode = "FlatFace"
    sk.addGeometry(Part.Circle(App.Vector(), App.Vector(0, 0, 1), 5))
    pad = other.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 10
    body = doc.addObject("PartDesign::Body", "Body")
    doc.recompute()
    faces = pad.Shape.Faces
    face = "Face%d" % (max(range(len(faces)), key=lambda i: faces[i].CenterOfMass.z) + 1)
    Gui.ActiveDocument.ActiveView.setActiveObject("pdbody", body)
    out("start", option)
    datum = attach(doc, body, [(other, "Pad." + face)], option)
    sup = datum.AttachmentSupport
    ok = datum.isValid() and abs(datum.Placement.Base.z - 10) < 1e-6
    out(option, "valid", datum.isValid(), "z", round(datum.Placement.Base.z, 6), "support", [(o.Name, s) for o, s in sup])
    App.closeDocument(doc.Name)
    return ok

try:
    res = {o: case(o) for o in ("radioDependent", "radioIndependent")}
    if all(res.values()):
        out("NOT_REPRODUCED: both copies give a valid datum on the face", res)
    else:
        out("REPRODUCED: datum attached through a copy of another body's face is wrong", res)
except Exception:
    traceback.print_exc(file=log); out("UNCLEAR: exception")
log.flush(); os._exit(0)
