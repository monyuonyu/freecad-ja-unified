# Issue 26419: with "Update view" (recompute on change) unchecked in a pattern's task panel, changing
# the occurrences and pressing OK does not update the pattern. Needs the GUI: opens the LinearPattern
# task, unchecks the box, sets 3 occurrences in the panel, accepts, recomputes and checks the volume.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
if not App.GuiUp:
    P("NOT_REPRODUCED (needs the GUI)")
    sys.exit(0)
import FreeCADGui as Gui
from PySide import QtGui
from PySide.QtGui import QApplication
doc = App.newDocument("t26419")
body = doc.addObject("PartDesign::Body", "Body")
box = body.newObject("PartDesign::AdditiveBox", "Box")
box.Length = box.Width = box.Height = 10
pat = body.newObject("PartDesign::LinearPattern", "LinearPattern")
pat.Originals = [box]
pat.Direction = (body.Origin.OriginFeatures[0], [""])
pat.Length = 40
pat.Occurrences = 2
doc.recompute()
P("before:", pat.Occurrences, round(pat.Shape.Volume, 3))
Gui.getDocument(doc.Name).setEdit(pat.Name)
QApplication.processEvents()
cb = Gui.getMainWindow().findChild(QtGui.QCheckBox, "checkBoxUpdateView")
spins = [s for s in Gui.getMainWindow().findChildren(QtGui.QSpinBox, "spinOccurrences") if s.text() == "2"]
if cb is None or len(spins) != 1:
    P("NOT_REPRODUCED (task panel widgets not found: checkbox %r, spins %d)" % (cb, len(spins)))
    os._exit(0)
cb.setChecked(False)
spins[0].lineEdit().setText("3")
spins[0].interpretText()
QApplication.processEvents()
Gui.Control.activeTaskDialog().accept()
QApplication.processEvents()
doc.recompute()
vol = pat.Shape.Volume
P("after OK: Occurrences", pat.Occurrences, "volume", round(vol, 3), "touched", "Touched" in pat.State)
P("REPRODUCED (pattern not updated: volume %.1f instead of 3000)" % vol if abs(vol - 3000) > 1e-3 else "NOT_REPRODUCED")
os._exit(0)
