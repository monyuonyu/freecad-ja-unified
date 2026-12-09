# Issue 24934: in the sketch element list filtered to hide construction geometry, a Shift range
# selection from the first to the last row also selected the hidden rows between them (and Delete
# then removed geometry the user could not see). GUI: a line, a construction circle and a line;
# hide construction geometry with the filter, click row 1 and Shift-click row 3, read the selection.
import os, traceback
import FreeCAD as App, FreeCADGui as Gui, Part
from PySide import QtCore, QtWidgets
from PySide6.QtTest import QTest
LOG = os.path.join(os.environ.get("TMPDIR", "/tmp"), "issue_24934.log")
def events(ms=300):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
res = "NOT_REPRODUCED (inconclusive): element list not found"
try:
    V = App.Vector
    g = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Sketcher/General")
    g.SetBool("ElementFilterEnabled", True)
    g.SetInt("ElementFilterState", 0x7FFFFFFF & ~2)   # every type but construction geometry
    mw = Gui.getMainWindow(); mw.showMaximized(); events(500)
    doc = App.newDocument("e24934")
    sk = doc.addObject("Sketcher::SketchObject", "Sketch")
    sk.addGeometry(Part.LineSegment(V(0, 0, 0), V(10, 0, 0)))
    sk.addGeometry(Part.Circle(V(20, 0, 0), V(0, 0, 1), 3), True)
    sk.addGeometry(Part.LineSegment(V(0, 10, 0), V(10, 10, 0)))
    doc.recompute()
    Gui.ActiveDocument.setEdit(sk.Name); events(1500)
    lists = [w for w in QtWidgets.QApplication.allWidgets() if isinstance(w, QtWidgets.QListWidget) and w.objectName() == "listWidgetElements"]
    flt = [w for w in QtWidgets.QApplication.allWidgets() if isinstance(w, QtWidgets.QListWidget) and w.count() > 5 and w.objectName() != "listWidgetElements"]
    box = [w for w in QtWidgets.QApplication.allWidgets() if isinstance(w, QtWidgets.QCheckBox) and w.objectName() == "filterBox"]
    if lists:
        el = lists[0]
        el.window().activateWindow(); el.setFocus(); events(300)
        hidden = [el.item(i).isHidden() for i in range(el.count())]
        Gui.Selection.clearSelection()
        r0 = el.visualItemRect(el.item(0)).center(); r2 = el.visualItemRect(el.item(2)).center()
        # the list reacts to itemPressed and reads the keyboard modifiers of the application
        QTest.mouseClick(el.viewport(), QtCore.Qt.LeftButton, QtCore.Qt.NoModifier, r0); events()
        el.itemPressed.emit(el.item(0)); events()
        QTest.keyPress(el, QtCore.Qt.Key_Shift); events(100)
        el.itemPressed.emit(el.item(2)); events()
        QTest.keyRelease(el, QtCore.Qt.Key_Shift); events(100)
        sel = ["Edge%d" % (i + 1) for i in range(el.count()) if el.item(i).isSelected()]
        sel += [s.split(".")[-1] for o in Gui.Selection.getSelectionEx("", 0) for s in o.SubElementNames]
        sel = sorted(set(sel))
        info = "hidden rows %s, selected %s, visible %s, rect %s" % (hidden, sel, el.isVisible(), el.visualItemRect(el.item(0)))
        if "Edge2" in sel:
            res = "REPRODUCED: the hidden construction circle was selected (%s)" % info
        elif "Edge2" not in sel and sel:
            res = "NOT_REPRODUCED: only the shown rows were selected (%s)" % info
        else:
            res = "NOT_REPRODUCED (inconclusive): %s" % info
    Gui.ActiveDocument.resetEdit()
except Exception:
    res = "NOT_REPRODUCED (inconclusive): " + traceback.format_exc()[-300:]
print(res)
open(LOG, "w").write(res + "\n")
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
QtCore.QTimer.singleShot(3000, lambda: os._exit(0))
