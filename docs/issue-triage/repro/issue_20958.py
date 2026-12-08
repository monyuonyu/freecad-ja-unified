# Issue 20958: after typing the first key of a multi-key shortcut and waiting past the
# delay, the next multi-key shortcut does not work. Part WB, scenario of Roy-043:
# V (wait) then V,F should switch to the perspective camera (Std_PerspectiveCamera).
# Run in the GUI (xvfb).
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets, QtGui
from PySide6.QtTest import QTest
class _O(list):
    def append(self, x):
        list.append(self, x); open("/tmp/b30_out.txt", "a").write(x + "\n")
out = _O()
def events(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()
def cam():
    c = Gui.ActiveDocument.ActiveView.getCameraNode()
    return round(c.position.getValue()[0], 3), round(c.position.getValue()[2], 3)
def away():
    c = Gui.ActiveDocument.ActiveView.getCameraNode(); c.position.setValue(5000, 0, 5000); events(200)
def target():
    w = QtWidgets.QApplication.focusWidget()
    return w or Gui.getMainWindow()
try:
    Gui.activateWorkbench("PartWorkbench")
    doc = App.newDocument("K"); doc.addObject("Part::Box", "Box"); doc.recompute(); events(800)
    mw = Gui.getMainWindow(); mw.show(); mw.activateWindow(); mw.raise_()
    try:
        QtWidgets.QApplication.setActiveWindow(mw)
    except Exception:
        pass
    mw.windowHandle().requestActivate(); QTest.qWaitForWindowActive(mw.windowHandle(), 3000)
    out.append("main window active: %s" % mw.isActiveWindow())
    view = Gui.ActiveDocument.ActiveView
    gl = [w for w in mw.findChildren(QtWidgets.QWidget) if w.metaObject().className() in ("Gui::View3DInventorViewer", "QuarterWidget", "SIM::Coin3D::Quarter::QuarterWidget")]
    if gl: gl[0].setFocus(); events(200)
    out.append("focus: %s, shortcut V,F -> %s" % (target().metaObject().className(), Gui.Command.get("Std_ViewFitAll").getShortcut() if hasattr(Gui.Command.get("Std_ViewFitAll"), "getShortcut") else "?"))
    Gui.runCommand("Std_ViewFitAll"); events(300); fitted = cam(); out.append("fitted camera %s" % (fitted,)); away()
    # control: V,F directly
    QTest.keyClick(mw.windowHandle(), QtCore.Qt.Key_V); QTest.keyClick(mw.windowHandle(), QtCore.Qt.Key_F); events(800)
    control = cam()
    out.append("control V,F -> camera %s" % (control,))
    away()
    # scenario: V, wait past the delay, then V,F
    def probe():
        m = QtWidgets.QApplication.activeModalWidget(); pp = QtWidgets.QApplication.activePopupWidget()
        out.append("probe: modal=%s popup=%s" % (m and (m.metaObject().className(), m.windowTitle()), pp and pp.metaObject().className()))
        if pp: pp.close()
        if m: m.close()
    QtCore.QTimer.singleShot(1000, probe)
    QTest.keyClick(mw.windowHandle(), QtCore.Qt.Key_V); out.append("lone V sent"); events(1500)
    QTest.keyClick(mw.windowHandle(), QtCore.Qt.Key_V); QTest.keyClick(mw.windowHandle(), QtCore.Qt.Key_F); events(800)
    after = cam()
    out.append("V (wait 1.5s) then V,F -> camera %s" % (after,))
    if control != fitted:
        out.append("ERROR: the control V,F did not work either; key events do not reach the shortcuts here")
    elif after != fitted:
        out.append("REPRODUCED: after a lone V and a wait, V,F no longer works")
    else:
        out.append("NOT_REPRODUCED: V,F works after a lone V and a wait")
except Exception:
    out.append("ERROR " + traceback.format_exc())
os._exit(0)
