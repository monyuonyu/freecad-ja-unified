# Issue 28187 (GUI, xvfb): stepping a QuantitySpinBox (Hole diameter: unit mm, minimum 1e-6 mm)
# down to its minimum with the step buttons switches the shown unit to nm, and stepping up again
# stays in nm (+1 nm per step) instead of going back to whole mm.
import os, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
def out(*a):
    os.write(1, (" ".join(map(str, a)) + "\n").encode())
def run():
    try:
        holder = QtWidgets.QWidget(Gui.getMainWindow()); lay = QtWidgets.QVBoxLayout(holder)
        spin = Gui.UiLoader().createWidget("Gui::QuantitySpinBox"); lay.addWidget(spin)
        holder.show(); Gui.updateGui()
        spin.setProperty("unit", "mm")
        spin.setProperty("minimum", 1e-6)   # PartDesign::Hole diameterRange lower bound (10*Confusion)
        spin.setProperty("rawValue", 3.0)
        Gui.updateGui()
        out("start:", spin.text(), spin.property("rawValue"))
        for i in range(4):
            spin.stepBy(-1); Gui.updateGui()
            out("down", i + 1, ":", spin.text(), spin.property("rawValue"))
        for i in range(3):
            spin.stepBy(1); Gui.updateGui()
            out("up", i + 1, ":", spin.text(), spin.property("rawValue"))
        raw = spin.property("rawValue")
        out("REPRODUCED" if raw < 0.5 else "NOT_REPRODUCED", "after 3 steps up from the minimum rawValue =", raw, "mm, text =", spin.text())
    except Exception:
        import traceback; out("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(2000, run)
