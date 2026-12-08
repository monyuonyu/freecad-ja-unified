# Issue 19898: keyboard shortcuts stop working when the main menu bar is hidden.
# GUI script (xvfb): press Ctrl+N with the menu bar shown and hidden, count new documents.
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
def press(mw):
    n = len(App.listDocuments())
    target = QtWidgets.QApplication.focusWidget() or mw
    QtTest.QTest.keyClick(target, QtCore.Qt.Key_N, QtCore.Qt.ControlModifier); pump()
    return len(App.listDocuments()) - n
def go():
    try:
        mw = Gui.getMainWindow(); mw.activateWindow(); mw.raise_(); pump(500)
        a = Gui.Command.get("Std_New").getShortcut() if hasattr(Gui.Command, "get") else "?"
        out("Std_New shortcut:", a, "| menubar visible:", mw.menuBar().isVisible())
        shown = press(mw)
        mw.menuBar().hide(); pump()
        hidden = press(mw)
        out("new docs with menubar shown:", shown, "hidden:", hidden)
        if shown >= 1 and hidden == 0: out("REPRODUCED: Ctrl+N works with the menu bar shown but not when hidden")
        elif shown >= 1 and hidden >= 1: out("NOT_REPRODUCED: Ctrl+N works with the menu bar hidden too")
        else: out("NOT_REPRODUCED (test invalid): Ctrl+N did nothing even with the menu bar shown")
    except Exception as e:
        out("NOT_REPRODUCED (error):", repr(e))
    os._exit(0)
QtCore.QTimer.singleShot(2500, go)
