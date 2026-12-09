# Issue 29817 (GUI, xvfb): "Reorder Children" on a group prints
# 'addMetaMethod: Cannot add dynamic method "sortItems()" ... No Wrapper found.'
import os, sys, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
LOG = open(os.environ.get("TRIAGE_PILOT", ".") + "/repro/issue_29817.log", "w")
def log(*a):
    LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
msgs = []
def handler(t, ctx, m):
    msgs.append(m)
def close_dialogs():
    for w in QtWidgets.QApplication.topLevelWidgets():
        if isinstance(w, QtWidgets.QDialog) and w.isVisible():
            log("dialog:", w.metaObject().className(), w.windowTitle()); w.reject()
    for w in Gui.getMainWindow().findChildren(QtWidgets.QDialog):
        pass
def run():
    try:
        d = App.newDocument("T")
        g = d.addObject("App::DocumentObjectGroup", "Group")
        for n in ("A", "B", "C"):
            g.addObject(d.addObject("Part::Box", n))
        d.recompute()
        Gui.Selection.clearSelection(); Gui.Selection.addSelection(d.Name, "Group")
        old = QtCore.qInstallMessageHandler(handler)
        import bimcommands.BimReorder  # registers BIM_Reorder (same as the BIM workbench)
        cmds = [c for c in Gui.listCommands() if "eorder" in c]
        log("commands:", cmds)
        QtCore.QTimer.singleShot(1500, close_dialogs)
        Gui.runCommand("BIM_Reorder")
        QtWidgets.QApplication.processEvents()
        QtCore.qInstallMessageHandler(old)
        hit = [m for m in msgs if "sortItems" in m or "addMetaMethod" in m]
        log("qt messages:", msgs[:5])
        log("REPRODUCED: " + hit[0] if hit else "NOT_REPRODUCED: no addMetaMethod warning seen")
    except Exception:
        import traceback; log("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(3000, run)
