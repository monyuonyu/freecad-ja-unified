# Issue 22289: preferences search results popup stays put when the preferences dialog is moved.
# Needs LANG=C (the search for "color" finds nothing in a Japanese UI). Run: LANG=C LC_ALL=C b3_1/rungui.sh repro/issue_22289.py
# GUI script: run with the FreeCAD GUI (xvfb). Writes the verdict to stdout and exits.
import os, sys, time
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
R = {}
def wait(pred, ms=5000):
    t = time.monotonic() + ms / 1000
    while not pred() and time.monotonic() < t:
        QtWidgets.QApplication.processEvents(); time.sleep(0.02)
    return pred()
def popup_of(dlg):
    for w in dlg.findChildren(QtWidgets.QListWidget):
        if w.isWindow() and w.isVisible(): return w
def inspect():
    dlg = QtWidgets.QApplication.activeModalWidget()
    try:
        R["dialog"] = type(dlg).__name__ if dlg else None
        s = dlg.findChild(QtWidgets.QLineEdit, "searchBox") if dlg else None
        if s is None: R["err"] = "search box not found"; return
        s.setFocus(); s.setText("color")
        if not wait(lambda: popup_of(dlg) is not None):
            R["err"] = "popup not shown; lists=%s" % [(w.isWindow(), w.isVisible(), w.count()) for w in dlg.findChildren(QtWidgets.QListWidget)]; return
        p = popup_of(dlg)
        b = p.pos() - s.mapToGlobal(QtCore.QPoint(0, 0))
        dlg.move(dlg.pos() + QtCore.QPoint(60, 40))
        wait(lambda: False, 400)
        a = p.pos() - s.mapToGlobal(QtCore.QPoint(0, 0))
        R["before"] = (b.x(), b.y()); R["after"] = (a.x(), a.y())
    except Exception as e:
        R["err"] = repr(e)
    finally:
        if dlg: dlg.reject()
def out(*a): os.write(1, (" ".join(str(x) for x in a) + "\n").encode())
def finish():
    out("result:", R)
    if "err" in R: out("NOT_REPRODUCED: could not test:", R["err"])
    elif abs(R["before"][0] - R["after"][0]) > 2 or abs(R["before"][1] - R["after"][1]) > 2:
        out("REPRODUCED: popup offset to the search box changed after moving the dialog", R["before"], "->", R["after"])
    else: out("NOT_REPRODUCED: popup followed the dialog")
    sys.stdout.flush(); os._exit(0)
def go():
    QtCore.QTimer.singleShot(800, inspect)
    Gui.showPreferences()
    finish()
QtCore.QTimer.singleShot(1500, go)
