# Issue 31754: Part Extrude with a closed planar face as the profile leaves "Create solid" unticked
# (DlgExtrusion::autoSolid only counted closed wires/edges). GUI: select a face feature, open
# Part_Extrude and read the state of the "Create solid" check box.
import os, traceback
import FreeCAD as App, FreeCADGui as Gui, Part
from PySide import QtCore, QtWidgets
def events(ms=300):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
res = "NOT_REPRODUCED (inconclusive): dialog not found"
try:
    doc = App.newDocument("e31754")
    f = doc.addObject("Part::Feature", "Face")
    f.Shape = Part.Face(Part.makePolygon([App.Vector(0, 0, 0), App.Vector(10, 0, 0), App.Vector(10, 10, 0), App.Vector(0, 0, 0)]))
    doc.recompute(); events()
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(f)
    Gui.runCommand("Part_Extrude", 0); events(1000)
    boxes = [w for w in QtWidgets.QApplication.allWidgets() if isinstance(w, QtWidgets.QCheckBox) and w.objectName() == "chkSolid"]
    if boxes:
        checked = boxes[0].isChecked()
        res = ("NOT_REPRODUCED: Create solid is ticked" if checked else "REPRODUCED: Create solid is unticked for a face profile")
    Gui.Control.closeDialog()
except Exception:
    print(traceback.format_exc())
print(res)
open(os.path.join(os.environ.get("TMPDIR", "/tmp"), "issue_31754.log"), "w").write(res + "\n")
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
QtCore.QTimer.singleShot(3000, lambda: os._exit(0))
