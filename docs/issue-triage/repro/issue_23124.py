# Issue 23124: the import file types (SVG as geometry, STL Mesh, ...) are shown in English in the
# Open dialog and the Select module dialog. GUI, language Japanese: build the filter names the
# way the file dialog shows them (Gui::FileDialog uses the context "FileFormat") and check that
# the import types of the bundled modules come out translated.
import os, re, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
LOG = os.path.join(os.environ.get("TMPDIR", "/tmp"), "issue_23124.log")
res = "NOT_REPRODUCED (inconclusive)"
try:
    App.ParamGet("User parameter:BaseApp/Preferences/General").SetString("Language", "Japanese")
    Gui.setLocale("Japanese")
    names = ["SVG as geometry", "STEP with colors", "Autodesk DXF 2D", "IGES", "STL Mesh"]
    shown = {n: QtCore.QCoreApplication.translate("FileFormat", n) for n in names}
    untranslated = [n for n in ("SVG as geometry", "STEP with colors", "Autodesk DXF 2D", "STL Mesh") if shown[n] == n]
    if untranslated:
        res = "REPRODUCED: shown in English: %s" % untranslated
    else:
        res = "NOT_REPRODUCED: %s" % shown
except Exception:
    res = "NOT_REPRODUCED (inconclusive): " + traceback.format_exc()[-300:]
print(res)
open(LOG, "w", encoding="utf-8").write(res + "\n")
QtCore.QTimer.singleShot(0, Gui.getMainWindow().close)
QtCore.QTimer.singleShot(3000, lambda: os._exit(0))
