# Issue 8016: per-face colors (DiffuseColor) after the number of faces of a shape changes:
# right after recompute all faces take the first color, but after save and reopen they take ShapeColor.
# GUI only (xvfb). Output goes to /tmp/b42/8016.log
import os, traceback, tempfile
log = open("/tmp/b42/8016.log", "w")
def out(*a): print(*a, file=log); log.flush()
import FreeCAD as App, FreeCADGui as Gui, Part
from PySide import QtCore
def events(ms=200):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec()
def cols(vo):
    return [tuple(round(x, 2) for x in c[:3]) for c in vo.DiffuseColor]
def run():
    d = tempfile.mkdtemp(); fn = os.path.join(d, "dc.FCStd")
    doc = App.newDocument("dc")
    f = doc.addObject("Part::Feature", "F")
    f.Shape = Part.makeBox(10, 10, 10)
    doc.recompute(); events(300)
    vo = f.ViewObject
    vo.ShapeColor = (0.5, 0.5, 0.5)
    vo.DiffuseColor = [(1.0, 0.0, 0.0)] + [(0.0, 1.0, 0.0)] * 5
    events(200)
    out("box 6 faces:", cols(vo))
    # change to a triangular prism (5 faces)
    w = Part.makePolygon([App.Vector(0, 0, 0), App.Vector(10, 0, 0), App.Vector(0, 10, 0), App.Vector(0, 0, 0)])
    f.Shape = Part.Face(w).extrude(App.Vector(0, 0, 10))
    doc.recompute(); events(300)
    after = cols(vo)
    out("prism 5 faces, before save:", after, "ShapeColor", tuple(round(x, 2) for x in vo.ShapeColor[:3]))
    doc.saveAs(fn); App.closeDocument(doc.Name); events(300)
    doc = App.openDocument(fn); events(500)
    vo = doc.getObject("F").ViewObject
    reopened = cols(vo)
    out("prism after reopen:", reopened, "ShapeColor", tuple(round(x, 2) for x in vo.ShapeColor[:3]))
    if after != reopened:
        out("REPRODUCED: face colors differ before save (%r) and after reopen (%r)" % (after, reopened))
    else:
        out("NOT_REPRODUCED", after)
try:
    run()
except Exception:
    out(traceback.format_exc()); out("UNCLEAR (script error)")
log.close()
os._exit(0)
