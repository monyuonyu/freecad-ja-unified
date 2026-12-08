# Issue 15873: the tree view icon size preference only changes line height; object icons stay small.
# GUI only (xvfb). Output goes to /tmp/b42/15873.log
import os, traceback
log = open("/tmp/b42/15873.log", "w")
def out(*a): print(*a, file=log); log.flush()
import FreeCAD as App, FreeCADGui as Gui
import Part, PartGui
from PySide import QtCore, QtGui, QtWidgets
def events(ms=200):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
def run():
    trees = [t for t in Gui.getMainWindow().findChildren(QtWidgets.QTreeWidget) if t.inherits("Gui::TreeWidget")]
    out("initial tree iconSize", [t.iconSize().height() for t in trees])
    doc = App.newDocument("T15873")
    old = doc.addObject("Part::Box", "OldBox"); doc.recompute(); events(400)
    p = App.ParamGet("User parameter:BaseApp/Preferences/TreeView")
    p.SetInt("IconSize", 40); events(400)
    new = doc.addObject("Part::Box", "NewBox"); doc.recompute(); events(400)
    def h(obj):
        r = []
        for t in trees:
            for it in t.findItems(obj.Label, QtCore.Qt.MatchExactly | QtCore.Qt.MatchRecursive, 0):
                ic = it.icon(0)
                pm = ic.pixmap(QtCore.QSize(40, 40), 1.0)
                r.append((t.iconSize().height(), pm.height(), [s.height() for s in ic.availableSizes()]))
        return r
    ho, hn = h(old), h(new)
    out("after IconSize=40: existing box (treeIconSize, pixmap h, available)", ho)
    out("after IconSize=40: new box", hn)
    if ho and hn and ho[0][1] < 40 <= hn[0][1]:
        out("REPRODUCED: existing object icon stays %d px while new objects get %d px" % (ho[0][1], hn[0][1]))
    elif ho and ho[0][1] < 40:
        out("REPRODUCED: object icons stay small", ho, hn)
    else:
        out("NOT_REPRODUCED", ho, hn)
try:
    run()
except Exception:
    traceback.print_exc(file=log)
log.flush(); os._exit(0)
