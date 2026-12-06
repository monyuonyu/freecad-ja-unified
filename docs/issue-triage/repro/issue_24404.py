# Issue 24404: changing the Sketcher pref "Force orthographic camera when entering edit" switches the
# active 3D view to orthographic even with no sketch. Run with run_gui.sh; log in /tmp/issue_24404.log.
# Step 1: write the Sketcher parameter itself (what the check box stores).
# Step 2: save every preference page like pressing Apply/OK in the dialog (the suspected cause:
#         the 3D View page re-writes "Orthographic" and View3DSettings::OnChange resets the camera).
import FreeCAD as App, FreeCADGui as Gui, sys, os
from PySide import QtWidgets
log = open("/tmp/issue_24404.log", "w")
def pump(n=30):
    for _ in range(n): QtWidgets.QApplication.processEvents()
def cam():
    return Gui.ActiveDocument.ActiveView.getCameraType()
doc = App.newDocument("t"); pump()
Gui.activateWorkbench("SketcherWorkbench"); pump()
Gui.ActiveDocument.ActiveView.setCameraType("Perspective"); pump()
log.write("start: %s\n" % cam())
sk = App.ParamGet("User parameter:BaseApp/Preferences/Mod/Sketcher/General")
sk.SetBool("ForceOrtho", not sk.GetBool("ForceOrtho", False)); pump()
after1 = cam(); log.write("after writing ForceOrtho param: %s\n" % after1)
Gui.ActiveDocument.ActiveView.setCameraType("Perspective"); pump()
# Step 2: open the preferences dialog non-modally and press Apply
from PySide import QtCore
def press_apply():
    for w in QtWidgets.QApplication.topLevelWidgets():
        if w.isVisible() and w.inherits("Gui::Dialog::DlgPreferencesImp"):
            # toggle the sketcher check box like a user, then Apply + OK
            for cb in w.findChildren(QtWidgets.QCheckBox, "checkBoxTVForceOrtho"):
                cb.setChecked(not cb.isChecked())
            bb = w.findChild(QtWidgets.QDialogButtonBox)
            b = bb.button(QtWidgets.QDialogButtonBox.Ok) if bb else None
            log.write("dialog found, ok button %s\n" % bool(b)); log.flush()
            if b: b.click()
            return
    log.write("dialog not found\n")
QtCore.QTimer.singleShot(3000, press_apply)
Gui.runCommand("Std_DlgPreferences", 0)
pump(50)
after2 = cam(); log.write("after preferences dialog OK: %s\n" % after2)
if after1 == "Orthographic" or after2 == "Orthographic":
    log.write("REPRODUCED: camera switched to orthographic (param write: %s, dialog: %s)\n" % (after1, after2))
else:
    log.write("NOT_REPRODUCED: camera stayed perspective\n")
log.close(); os._exit(0)
