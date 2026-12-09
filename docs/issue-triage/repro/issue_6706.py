# Issue 6706: keyboard shortcuts do not work in an undocked document window (View > Document window > Undocked).
# GUI: make a document, undock its 3D view, give it focus and type the shortcuts "0" (isometric) and "1" (front)
# with QtTest (goes through Qt's shortcut map), then read the camera direction. Docked first as a control.
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets, QtGui
try:
    from PySide import QtTest
except ImportError:
    from PySide6 import QtTest
def events(ms=300):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
LOG = open(os.path.join(os.environ.get("TMPDIR", "/tmp"), "issue_6706.log"), "w")
def P(*a):
    print(*a, flush=True); LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
def press(view, key):
    tgt = QtWidgets.QApplication.focusWidget() or view.graphicsView()
    QtTest.QTest.keyClick(tgt, key); events(400)
def direction(view):
    v = view.getViewDirection(); return (round(v.x, 2) + 0.0, round(v.y, 2) + 0.0, round(v.z, 2) + 0.0)
res = "NOT_REPRODUCED (inconclusive)"
try:
    App.ParamGet("User parameter:BaseApp/Preferences/View").SetBool("UseNavigationAnimations", False)
    d = App.newDocument("T6706"); d.addObject("Part::Box", "Box"); d.recompute()
    mw = Gui.getMainWindow(); mw.show(); events(800)
    view = Gui.ActiveDocument.ActiveView
    cmd = {k: Gui.Command.get(k).getShortcut() for k in ("Std_ViewIsometric", "Std_ViewFront")}
    P("shortcuts", cmd)
    view.viewTop(); events(300)
    view.graphicsView().setFocus(); events(300)
    press(view, QtCore.Qt.Key_1); docked = direction(view)
    P("docked: after key 1 view direction", docked, "focus", type(QtWidgets.QApplication.focusWidget()).__name__)
    gdoc = Gui.getDocument("T6706")
    area = mw.findChild(QtWidgets.QMdiArea)
    for sw in area.subWindowList():
        if sw.widget() is not None and sw.widget().metaObject().className() == "Gui::View3DInventor":
            area.setActiveSubWindow(sw)
    events(400)
    P("active before undock", area.activeSubWindow().widget().metaObject().className() if area.activeSubWindow() else None)
    Gui.runCommand("Std_ViewUndock", 0); events(1200)
    tops = [w for w in QtWidgets.QApplication.topLevelWidgets() if w.isVisible() and w is not mw]
    P("undocked top-level windows", [w.metaObject().className() for w in tops])
    view = gdoc.ActiveView
    view.viewTop(); events(300)
    for w in tops:
        w.activateWindow(); w.raise_()
    view.graphicsView().setFocus()
    events(500)
    P("focus widget", QtWidgets.QApplication.focusWidget().metaObject().className() if QtWidgets.QApplication.focusWidget() else None,
      "active window", QtWidgets.QApplication.activeWindow().metaObject().className() if QtWidgets.QApplication.activeWindow() else None)
    press(view, QtCore.Qt.Key_1); und = direction(view)
    P("undocked: after key 1 view direction", und)
    front = (0.0, 1.0, 0.0)
    if not tops:
        res = "NOT_REPRODUCED (inconclusive): the view did not become a separate window under xvfb"
    elif docked == front and und != front:
        res = "REPRODUCED: shortcut 1 turns the docked view to the front but not the undocked one (%s)" % (und,)
    elif docked == front and und == front:
        res = "NOT_REPRODUCED: shortcut 1 works docked and undocked"
    else:
        res = "NOT_REPRODUCED (inconclusive): the control (docked) did not react: %s" % (docked,)
except Exception:
    traceback.print_exc()
P(res)
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
QtCore.QTimer.singleShot(3000, lambda: os._exit(0))
