# Issue 24168: after the expression editor of a field is closed (OK, or Reset = discard the expression),
# the keyboard focus should be back in that field.
# Run with GUI FreeCAD. Makes Body > Sketch (rectangle) > Pad, opens the Pad task panel, focuses the
# Length field, opens the expression editor by typing "=", then closes it (1) with OK after typing "12",
# (2) by pressing the Reset (discard) button. After each, checks QApplication.focusWidget() is the
# Length field (or its line edit). REPRODUCED if focus is elsewhere.
# Caveat: under xvfb (no window manager) the main window loses activation when the popup editor closes, so
# the script re-activates it first; whether a real desktop gives activation back cannot be seen here. Log: /tmp/issue_24168.log
import FreeCAD as App, FreeCADGui as Gui, os
from PySide import QtCore, QtGui, QtWidgets

LOG = open("/tmp/issue_24168.log", "w")   # GUI stdout is not always shown; the result is also logged here
def w(s):
    LOG.write(s + "\n"); LOG.flush(); print(s, flush=True)

def pump(n=30):
    for _ in range(n):
        QtWidgets.QApplication.processEvents()

def fw_desc():
    f = QtWidgets.QApplication.focusWidget()
    if f is None:
        return "None", None
    return "%s(%s) parent=%s" % (type(f).__name__, f.objectName(),
                                 f.parentWidget().objectName() if f.parentWidget() else None), f

def is_in(f, box):
    while f is not None:
        if "ExpressionInput" in f.metaObject().className():
            return False   # the editor is a child of the field; being in the editor is not "back in the field"
        if f is box:
            return True
        f = f.parentWidget()
    return False

def popup():
    for t in QtWidgets.QApplication.topLevelWidgets():
        if t.isVisible() and "ExpressionInput" in t.metaObject().className():
            return t
    p = QtWidgets.QApplication.activePopupWidget()
    return p

def run():
    try:
        import Part, Sketcher
        Gui.activateWorkbench("PartDesignWorkbench")
        doc = App.newDocument("t")
        body = doc.addObject("PartDesign::Body", "Body")
        sk = body.newObject("Sketcher::SketchObject", "Sketch")
        pts = [App.Vector(0, 0, 0), App.Vector(10, 0, 0), App.Vector(10, 10, 0), App.Vector(0, 10, 0)]
        for i in range(4):
            sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
        pad = body.newObject("PartDesign::Pad", "Pad")
        pad.Profile = sk
        pad.Length = 5
        doc.recompute()
        Gui.ActiveDocument.setEdit(pad)
        pump(60)
        mw = Gui.getMainWindow()
        mw.activateWindow()
        boxes = [b for b in mw.findChildren(QtWidgets.QWidget, "lengthEdit") if b.isVisible()]
        if not boxes:
            w("ERROR: lengthEdit not found"); return
        box = boxes[0]
        le = box.findChild(QtWidgets.QLineEdit) or box
        results = []
        for mode in ("ok", "reset"):
            le.setFocus(QtCore.Qt.OtherFocusReason); pump()
            w("[%s] before: %s" % (mode, fw_desc()[0]))
            QtTest_key(QtWidgets.QApplication.focusWidget() or box, "=")
            pump(30)
            p = popup()
            w("[%s] editor: %s" % (mode, p.metaObject().className() if p else None))
            if p is None:
                w("ERROR: expression editor did not open"); results.append(None); continue
            if mode == "ok":
                ed = p.findChild(QtWidgets.QPlainTextEdit, "expression")
                ed.setPlainText("12")
                pump()
                bb = p.findChild(QtWidgets.QDialogButtonBox)
                bb.button(QtWidgets.QDialogButtonBox.Ok).click()
            else:
                bb = p.findChild(QtWidgets.QDialogButtonBox)
                bb.button(QtWidgets.QDialogButtonBox.Reset).click()
            pump(40)
            w("[%s] editor still visible: %s, activeWindow: %s" % (mode, p.isVisible(),
              QtWidgets.QApplication.activeWindow().objectName() if QtWidgets.QApplication.activeWindow() else None))
            # xvfb has no window manager: give the main window activation back as a desktop would,
            # then ask where its focus is
            mw.activateWindow(); pump(20)
            d, f = fw_desc()
            ok = is_in(f, box)
            w("[%s] after: %s, in Length field: %s, expression now: %s" % (
                mode, d, ok, pad.ExpressionEngine))
            results.append(ok)
        if None in results:
            w("ERROR: could not test")
        elif all(results):
            w("NOT_REPRODUCED: focus returns to the Length field after OK and Reset")
        else:
            w("REPRODUCED: focus not in the Length field after closing the expression editor (ok=%s reset=%s)"
              % tuple(results))
    except Exception:
        import traceback; w(traceback.format_exc())
    finally:
        os._exit(0)

def QtTest_key(widget, ch):
    ev = QtGui.QKeyEvent(QtCore.QEvent.KeyPress, QtCore.Qt.Key_Equal, QtCore.Qt.NoModifier, ch)
    QtWidgets.QApplication.sendEvent(widget, ev)
    ev = QtGui.QKeyEvent(QtCore.QEvent.KeyRelease, QtCore.Qt.Key_Equal, QtCore.Qt.NoModifier, ch)
    QtWidgets.QApplication.sendEvent(widget, ev)

QtCore.QTimer.singleShot(2000, run)
