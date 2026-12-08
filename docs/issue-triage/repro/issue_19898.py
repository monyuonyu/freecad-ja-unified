# Issue 19898: keyboard shortcuts stop working when the main menu bar is hidden.
# GUI script (xvfb): with a document open and the 3D view focused, press Home (Std_ViewHome,
# a menu command, as in the report) with the menu bar shown and hidden, and count how often
# its action fires. (Ctrl+N is not usable here: in this build it is Unified_NewPart, and the
# focus moves to the new document's view.)
import os, time
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtGui, QtWidgets
try:
    from PySide import QtTest
except ImportError:
    from PySide6 import QtTest
def out(*a): os.write(1, (" ".join(str(x) for x in a) + "\n").encode())
def pump(ms=300):
    t = time.monotonic() + ms / 1000
    while time.monotonic() < t: QtWidgets.QApplication.processEvents(); time.sleep(0.01)
def go():
    try:
        mw = Gui.getMainWindow()
        App.newDocument("Shortcut19898"); pump(800)
        qaction = getattr(QtGui, "QAction", None) or QtWidgets.QAction
        acts = [a for a in mw.findChildren(qaction) if a.objectName() == "Std_ViewHome"]
        def inMenus(menu):
            for a in menu.actions():
                if a.objectName() == "Std_ViewHome": return a
                if a.menu():
                    r = inMenus(a.menu())
                    if r: return r
        act = inMenus(mw.menuBar())
        if act is None:
            out("NOT_REPRODUCED (test invalid): Std_ViewHome is not in the menus"); os._exit(0)
        out("Std_ViewHome shortcut:", act.shortcut().toString())
        fired = []
        act.triggered.connect(lambda *a: fired.append(1))
        view = [w for w in mw.findChildren(QtWidgets.QGraphicsView) if w.isVisible()]
        def press():
            n = len(fired)
            target = view[0] if view else mw
            target.setFocus(); pump(100)
            QtTest.QTest.keyClick(target, QtCore.Qt.Key_Home); pump()
            return len(fired) - n
        shown = press()
        mw.menuBar().hide(); pump()
        hidden = press()
        mw.menuBar().show(); pump()
        again = press()
        out("Home fired with the menu bar shown:", shown, "hidden:", hidden, "shown again:", again)
        if shown >= 1 and hidden == 0: out("REPRODUCED: Home works with the menu bar shown but not when hidden")
        elif shown >= 1 and hidden >= 1: out("NOT_REPRODUCED: Home works with the menu bar hidden too")
        else: out("NOT_REPRODUCED (test invalid): Home did nothing even with the menu bar shown")
    except Exception as e:
        out("NOT_REPRODUCED (error):", repr(e))
    os._exit(0)
QtCore.QTimer.singleShot(2500, go)
