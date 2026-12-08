# Issue 27997 (GUI, xvfb): "Store in Variable Set" leaves the new property at 0 until recompute.
# Open the real Fx dialog from a QuantitySpinBox bound to a sketch constraint, type an expression,
# tick "store in VarSet", accept, then read the new VarSet property BEFORE any recompute.
import os, FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
LOG = open(os.environ.get("RLOG", "/tmp/issue_27997.log"), "w")
def log(*a):
    LOG.write(" ".join(map(str, a)) + "\n"); LOG.flush()
def run():
    try:
        import Part, Sketcher
        doc = App.newDocument("Repro27997")
        vs = doc.addObject("App::VarSet", "VarSet")
        vs.addProperty("App::PropertyLength", "Length", "Base"); vs.Length = 20
        sk = doc.addObject("Sketcher::SketchObject", "Sketch")
        sk.addGeometry(Part.LineSegment(App.Vector(), App.Vector(7, 0, 0)), False)
        sk.addConstraint(Sketcher.Constraint("Distance", 0, 7))
        doc.recompute()
        p = App.ParamGet("User parameter:BaseApp/Preferences/ExpressionEditor")
        p.SetString("LastDocument", doc.Name); p.SetString("LastVarSet", vs.Name); p.SetString("LastGroup", "Base")
        holder = QtWidgets.QWidget(Gui.getMainWindow()); lay = QtWidgets.QVBoxLayout(holder)
        spin = Gui.UiLoader().createWidget("Gui::QuantitySpinBox"); lay.addWidget(spin)
        holder.show(); Gui.updateGui()
        spin.setProperty("unit", "mm")
        src = doc.addObject("App::FeaturePython", "Source"); src.addProperty("App::PropertyLength", "Len"); src.Len = 7
        spin.setProperty("binding", doc.Name + "#" + src.Name + ".Len")
        log("binding:", spin.property("binding"))
        icons = [w for w in spin.findChildren(QtWidgets.QLabel) if w.inherits("ExpressionLabel")]
        QtCore.QMetaObject.invokeMethod(icons[0], "clicked", QtCore.Qt.DirectConnection)
        Gui.updateGui()
        dlg = spin.findChild(QtWidgets.QDialog, "DlgExpressionInput")
        dlg.findChild(QtWidgets.QPlainTextEdit, "expression").setPlainText("<<VarSet>>.Length / 2")
        dlg.findChild(QtWidgets.QCheckBox, "checkBoxVarSets").setChecked(True)
        combo = dlg.findChild(QtWidgets.QComboBox, "comboBoxVarSet")
        for i in range(combo.count()):
            if combo.itemData(i, QtCore.Qt.UserRole + 1) == vs.Name: combo.setCurrentIndex(i)
        dlg.findChild(QtWidgets.QComboBox, "comboBoxGroup").setCurrentText("Base")
        dlg.findChild(QtWidgets.QLineEdit, "lineEditPropNew").setText("Height")
        Gui.updateGui()
        ok = dlg.findChild(QtWidgets.QDialogButtonBox, "buttonBox").button(QtWidgets.QDialogButtonBox.Ok)
        log("ok enabled:", ok.isEnabled())
        ok.click(); Gui.updateGui()
        log("VarSet props:", vs.PropertiesList)
        h = getattr(vs, "Height", None)
        log("Height right after OK (no recompute):", h, "expr:", vs.ExpressionEngine)
        log("spin rawValue:", spin.property("rawValue"))
        doc.recompute()
        log("Source.Len:", src.Len, src.ExpressionEngine)
        log("Height after recompute:", getattr(vs, "Height", None))
        if h is not None:
            log("REPRODUCED" if abs(h.Value) < 1e-9 else "NOT_REPRODUCED")
    except Exception:
        import traceback; log("ERROR", traceback.format_exc())
    os._exit(0)
QtCore.QTimer.singleShot(2000, run)
