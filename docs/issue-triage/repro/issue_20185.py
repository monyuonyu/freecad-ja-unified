# Issue 20185: in the MultiTransform panel, with "Recompute on change" (formerly "Update view")
# unticked, changes still recompute the feature. Run in the GUI (xvfb).
# Steps: Body > Box > Pocket-like feature (a small subtractive cylinder) > MultiTransform with a
# polar pattern; edit the MultiTransform, untick the box, then edit the polar pattern's
# occurrences in its sub-panel and see whether the MultiTransform shape changed.
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
def events(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
def log(x):
    open("/tmp/b32_out_20185.txt", "a").write(x + "\n")
try:
    Gui.activateWorkbench("PartDesignWorkbench"); events(300)
    doc = App.newDocument("MT")
    body = doc.addObject("PartDesign::Body", "Body")
    box = body.newObject("PartDesign::AdditiveBox", "Box"); box.Length = box.Width = 40; box.Height = 5
    cyl = body.newObject("PartDesign::SubtractiveCylinder", "Hole"); cyl.Radius = 2; cyl.Height = 20
    cyl.AttachmentOffset = App.Placement(App.Vector(15, 0, -5), App.Rotation())
    doc.recompute()
    pol = body.newObject("PartDesign::PolarPattern", "Polar")
    mt = body.newObject("PartDesign::MultiTransform", "MT")
    mt.Originals = [cyl]; mt.Transformations = [pol]
    pol.Axis = (doc.getObject("Z_Axis") or body.Origin.OriginFeatures[2], [""]); pol.Occurrences = 3
    doc.recompute(); events(300)
    v0 = mt.Shape.Volume
    log("start: occurrences %d, MT volume %.3f, state %s" % (pol.Occurrences, v0, mt.State))
    Gui.ActiveDocument.setEdit(mt); events(1500)
    cbs = [w for w in Gui.getMainWindow().findChildren(QtWidgets.QCheckBox) if w.objectName() == "checkBoxUpdateView" and w.isVisible()]
    log("visible update checkboxes: %s" % [(c.text(), c.isChecked()) for c in cbs])
    for c in cbs: c.setChecked(False)
    events(300)
    lists = [w for w in Gui.getMainWindow().findChildren(QtWidgets.QListWidget) if w.objectName() == "listTransformFeatures"]
    lw = lists[0]; lw.setCurrentRow(0)
    edit = [a for a in lw.actions() if a.text().replace("&", "") in ("Edit", "編集")]
    log("list actions: %s" % [a.text() for a in lw.actions()])
    edit[0].trigger(); events(1500)
    spins = [w for w in Gui.getMainWindow().findChildren(QtWidgets.QAbstractSpinBox) if w.isVisible() and "ccurrence" in (w.objectName() + str(w.toolTip()))]
    allsp = [(w.objectName(), w.metaObject().className()) for w in Gui.getMainWindow().findChildren(QtWidgets.QAbstractSpinBox) if w.isVisible()]
    log("visible spin boxes: %s" % allsp)
    cbs2 = [(w.objectName(), w.text(), w.isChecked()) for w in Gui.getMainWindow().findChildren(QtWidgets.QCheckBox) if w.isVisible()]
    log("visible checkboxes in sub panel: %s" % cbs2)
    if not spins:
        log("ERROR: occurrences spin box not found")
    else:
        sp = spins[0]
        log("setting occurrences to 6")
        def dumpModal():
            m = QtWidgets.QApplication.activeModalWidget()
            if m:
                log("modal dialog: %s %s" % (m.metaObject().className(), m.windowTitle()))
                os._exit(0)
        QtCore.QTimer.singleShot(8000, dumpModal)
        # Gui::UIntSpinBox keeps unsigned values shifted into QSpinBox's int range: from Python,
        # setValue(6) would mean 2^31 + 6 occurrences (that filled memory before 434a472fd).
        sp.setValue(6 - 2**31) if sp.metaObject().className() == "Gui::UIntSpinBox" else sp.setValue(6)
        log("setValue returned")
        events(2500)
        v1 = mt.Shape.Volume
        log("after occurrences=6 with recompute off: Polar.Occurrences=%s MT volume %.3f state %s" % (pol.Occurrences, v1, mt.State))
        if abs(v1 - v0) > 1e-6:
            log("REPRODUCED: the MultiTransform was recomputed although 'Recompute on change' is off")
        else:
            log("NOT_REPRODUCED: the MultiTransform was not recomputed")
except Exception:
    log("ERROR " + traceback.format_exc())
os._exit(0)
