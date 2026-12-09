# Issue 23304: after changing theme + Apply in Preferences, the "Mouse..." dialog
# of Navigation opens once more per theme change. Cause suspected: the
# clicked->onMouseButtonClicked connect is in DlgSettingsNavigation::loadSettings,
# which DlgPreferencesImp::reload() calls on every theme change.
# GUI (xvfb): count receivers of mouseButton.clicked before/after 2 theme changes.
import os
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
OUT = os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/tmp/out_23304.txt"
out = open(OUT, "w")
def p(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
state = {"n": []}
def count(dlg):
    b = dlg.findChild(QtWidgets.QPushButton, "mouseButton")
    if b is None:
        return None
    return b.receivers(QtCore.SIGNAL("clicked(bool)"))
def step():
    try:
        dlg = QtWidgets.QApplication.activeModalWidget()
        if dlg is None:
            QtCore.QTimer.singleShot(500, step); return
        c0 = count(dlg); p("receivers at open:", c0)
        combo = dlg.findChild(QtWidgets.QComboBox, "themesCombobox")
        p("themes:", [combo.itemText(i) for i in range(combo.count())], "current:", combo.currentText())
        bb = dlg.findChild(QtWidgets.QDialogButtonBox)
        apply_btn = bb.button(QtWidgets.QDialogButtonBox.Apply)
        cur = combo.currentIndex()
        for k in range(2):
            idx = (cur + 1 + k) % combo.count()
            combo.setCurrentIndex(idx)
            combo.activated.emit(idx)  # what a user pick emits (onThemeChanged listens to activated)
            QtWidgets.QApplication.processEvents()
            apply_btn.click()
            QtWidgets.QApplication.processEvents()
            p("after theme change", k + 1, "->", combo.currentText(), "apply enabled:", apply_btn.isEnabled(), "Theme param:", App.ParamGet("User parameter:BaseApp/Preferences/MainWindow").GetString("Theme"), "receivers:", count(dlg))
        c1 = count(dlg)
        if c0 is not None and c1 is not None and c1 > c0:
            p("REPRODUCED: mouseButton.clicked receivers grew %d -> %d (dialog would open %d times)" % (c0, c1, c1))
        else:
            p("NOT_REPRODUCED: receivers", c0, "->", c1)
        dlg.reject()
    except Exception:
        import traceback; p(traceback.format_exc())
        try: QtWidgets.QApplication.activeModalWidget().reject()
        except Exception: pass
QtCore.QTimer.singleShot(1000, step)
Gui.showPreferences("Display", 1)
out.close()
Gui.getMainWindow().close()
print(open(OUT).read())
