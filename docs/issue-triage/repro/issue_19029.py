# Issue 19029: a file with a TechDraw page opens with the modified flag set. Run in the GUI (xvfb).
import os, shutil, tempfile, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore
out = []
def events(ms):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()
try:
    t = tempfile.mkdtemp(); f = os.path.join(t, "open_modified2.FCStd")
    shutil.copy(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b30_19029/open_modified2.FCStd", f)
    d = App.openDocument(f); events(3000)
    g = Gui.getDocument(d.Name)
    touched = [o.Name for o in d.Objects if "Touched" in o.State]
    out.append("after open: Gui Modified=%s  touched objects=%s" % (g.Modified, touched))
    mod1 = g.Modified
    d.save(); App.closeDocument(d.Name); events(500)
    d = App.openDocument(f); events(3000); g = Gui.getDocument(d.Name)
    out.append("after save and reopen: Gui Modified=%s touched=%s" % (g.Modified, [o.Name for o in d.Objects if "Touched" in o.State]))
    if mod1 or g.Modified:
        out.append("REPRODUCED: the file opens with the modified flag set")
    else:
        out.append("NOT_REPRODUCED: the file opens unmodified")
except Exception:
    out.append("ERROR " + traceback.format_exc())
open("/tmp/b30_out.txt", "w").write("\n".join(out))
os._exit(0)
