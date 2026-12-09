# Issue 30441: the colour bar (Gui::SoFCColorBar) moves partly off screen after the document is
# saved (the thumbnail is rendered offscreen at a square size). Checked with a Mesh curvature
# object, which uses the same core colour bar as FEM: render the view at a fixed wide size before
# and after saving, and compare where the bar's non-background pixels are on the right side.
# GUI only (xvfb).
import os, sys, tempfile, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtGui
tmp = tempfile.mkdtemp(prefix="t30441-")
LOG = open(os.environ.get("TRIAGE_LOG", "/tmp/issue_30441.log"), "w")
def out(*a): print(*a, file=LOG); LOG.flush(); print(*a)
def events(ms=200):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
def bar_columns(path):
    img = QtGui.QImage(path)
    w, h = img.width(), img.height()
    bg = img.pixelColor(w // 2, 3)
    cols = []
    for x in range(w * 2 // 3, w):
        for y in range(0, h, 2):
            c = img.pixelColor(x, y)
            if abs(c.red() - bg.red()) + abs(c.green() - bg.green()) + abs(c.blue() - bg.blue()) > 60:
                cols.append(x); break
    return (min(cols), max(cols), len(cols)) if cols else None
def run():
    App.ParamGet("User parameter:BaseApp/Preferences/Document").SetBool("SaveThumbnail", True)
    import Mesh
    doc = App.newDocument("T30441")
    m = doc.addObject("Mesh::Feature", "Sph"); m.Mesh = Mesh.createSphere(10, 30)
    doc.recompute()
    c = doc.addObject("Mesh::Curvature", "Curv"); c.Source = m
    doc.recompute(); events(500)
    m.ViewObject.Visibility = False
    v = Gui.getDocument(doc.Name).ActiveView
    v.viewIsometric(); v.fitAll(); events(500)
    a = os.path.join(tmp, "before.png"); b = os.path.join(tmp, "after.png")
    v.saveImage(a, 1200, 600, "White"); events(300)
    doc.saveAs(os.path.join(tmp, "t.FCStd")); events(800)
    v.saveImage(b, 1200, 600, "White"); events(300)
    ca, cb = bar_columns(a), bar_columns(b)
    out("bar columns before (min,max,count):", ca, " after:", cb)
    if ca is None:
        out("UNCLEAR: no colour bar found")
    elif ca != cb:
        out("REPRODUCED: colour bar layout changed after save", ca, "->", cb)
    else:
        out("NOT_REPRODUCED: colour bar unchanged after save (Mesh curvature bar)")
try:
    run()
except Exception:
    traceback.print_exc(file=LOG)
sys.stdout.flush(); os._exit(0)
