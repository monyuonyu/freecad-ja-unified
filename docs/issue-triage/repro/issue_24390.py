# Issue 24390: the first-start box of the Start page is wider than the page on a 1280x800 screen,
# so the Done button is off to the right. GUI: open the Start page in a 1280x800 main window and
# compare the first-start widget's width hint with the width of the scroll area that shows it.
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
LOG = os.path.join(os.environ.get("TMPDIR", "/tmp"), "issue_24390.log")
L = open(LOG, "w")
def P(*a):
    s = " ".join(map(str, a)); print(s); L.write(s + "\n"); L.flush()
def events(ms=300):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
res = "NOT_REPRODUCED (inconclusive): first-start widget not found"
try:
    mw = Gui.getMainWindow()
    mw.showNormal(); mw.resize(1280, 800); events(500)
    Gui.runCommand("Start_Start", 0); events(1500)
    ws = [w for w in QtWidgets.QApplication.allWidgets() if w.metaObject().className() == "StartGui::FirstStartWidget"]
    P("main window", mw.width(), mw.height(), "first-start widgets", len(ws))
    for w in ws:
        sa = w.parent()
        while sa is not None and not isinstance(sa, QtWidgets.QScrollArea):
            sa = sa.parent()
        vw = sa.viewport().width() if sa is not None else -1
        hint = w.sizeHint().width(); mhint = w.minimumSizeHint().width()
        done = [b for b in w.findChildren(QtWidgets.QPushButton)]
        P("widget sizeHint", hint, "minimumSizeHint", mhint, "viewport", vw, "buttons", [(b.text(), b.mapTo(sa.viewport(), QtCore.QPoint(b.width(), 0)).x()) for b in done][-1:])
        if vw > 0 and mhint > vw:
            res = "REPRODUCED: first-start box needs %d px but the Start page shows %d px at 1280x800" % (mhint, vw)
        elif vw > 0:
            res = "NOT_REPRODUCED: first-start box needs %d px, the page has %d px" % (mhint, vw)
except Exception:
    P(traceback.format_exc())
P(res)
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
QtCore.QTimer.singleShot(3000, lambda: os._exit(0))
