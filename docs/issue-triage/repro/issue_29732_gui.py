# GUI variant of issue 29732: select "workpiece001 (Solid)" and run Part_RefineShape (GUI, xvfb).
import os
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
import sys
LOG = open('/tmp/ip02/issue_29732_gui.log', 'w')
def log(*a):
    print(*a, flush=True); LOG.write(' '.join(map(str, a)) + '\n'); LOG.flush()
def run():
    try:
        d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/29732/Refined.FCStd")
        Gui.activateWorkbench("PartWorkbench")
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(d.Name, "workpiece001_solid")
        Gui.runCommand("Part_RefineShape")
        d.recompute()
        Gui.updateGui()
        new = [o for o in d.Objects if o.TypeId == "Part::Refine"]
        log("refine objects:", [(o.Name, o.Source.Name, len(o.Shape.Faces)) for o in new])
        log("NOT_REPRODUCED: GUI Part_RefineShape finished without crash")
    except Exception as e:
        log("ERROR", e)
    QtCore.QTimer.singleShot(500, lambda: __import__("os")._exit(0))
QtCore.QTimer.singleShot(2000, run)
