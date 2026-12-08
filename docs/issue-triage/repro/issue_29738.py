# Issue 29738 (PR 29893; fixed upstream by #32530 + #33554): with multi-document editing, the Sketcher
# edit-mode toolbars ("Geometries", "Constraints", ...) become hidden/empty after editing a sketch
# in a second document or switching between documents while sketches are in edit.
# Check (GUI): edit a sketch in doc A, then create doc B and edit a sketch there, switch back to A,
# leave edit and edit again; after each step list which edit-mode toolbars are visible.
# Run with the GUI wrapper; output in /tmp/issue_29738.log.
import FreeCAD as App, FreeCADGui as Gui, os, sys
LOG = open("/tmp/issue_29738.log", "w")
def out(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()
from PySide import QtWidgets
# The integrated UI of freecad-plus hides these upstream toolbars while editing on purpose and shows
# its own "UnifiedStepBand" instead; then that band (visible and not empty) is what is checked.
NAMES = ["Geometries", "Constraints", "Sketcher Tools", "Sketcher Edit Tools"]
UNIFIED = ["UnifiedStepBand"]
def pump(n=40):
    for _ in range(n): QtWidgets.QApplication.processEvents()
def visible():
    mw = Gui.getMainWindow()
    names = UNIFIED if mw.findChildren(QtWidgets.QToolBar, "UnifiedStepBand") else NAMES
    return [n for n in names if any(t.isVisible() and t.actions() for t in mw.findChildren(QtWidgets.QToolBar, n))]
def expected():
    return 1 if Gui.getMainWindow().findChildren(QtWidgets.QToolBar, "UnifiedStepBand") else len(NAMES)
def step(tag):
    pump(); v = visible(); out("STEP", tag, v); return v
res = []
try:
    Gui.activateWorkbench("SketcherWorkbench"); pump()
    a = App.newDocument("A"); ska = a.addObject("Sketcher::SketchObject", "SketchA"); a.recompute(); pump()
    Gui.ActiveDocument.setEdit(ska.Name); res.append(step("A edit"))
    out("toolbars:", sorted((t.objectName(), t.isVisible(), len(t.actions())) for t in Gui.getMainWindow().findChildren(QtWidgets.QToolBar)))
    out("mainwindow visible:", Gui.getMainWindow().isVisible(), "edit:", Gui.ActiveDocument.getInEdit())
    b = App.newDocument("B"); skb = b.addObject("Sketcher::SketchObject", "SketchB"); b.recompute(); pump()
    Gui.setActiveDocument("B"); Gui.getDocument("B").setEdit(skb.Name); res.append(step("B edit"))
    Gui.getDocument("B").resetEdit(); step("B leave")
    Gui.setActiveDocument("A"); Gui.getMainWindow().setActiveWindow(Gui.getDocument("A").mdiViewsOfType("Gui::View3DInventor")[0]); res.append(step("switch to A"))
    Gui.getDocument("A").resetEdit(); step("A leave")
    Gui.getDocument("A").setEdit(ska.Name); res.append(step("A edit again"))
    Gui.getDocument("A").resetEdit(); pump()
    Gui.setActiveDocument("B"); Gui.getDocument("B").setEdit(skb.Name); res.append(step("B edit again"))
    bad = [i for i, v in enumerate(res) if len(v) < expected()]
    if bad:
        out("REPRODUCED: edit-mode toolbars missing in steps", bad, res)
    else:
        out("NOT_REPRODUCED: all edit-mode toolbars visible in every edit step")
except Exception as e:
    import traceback; out(traceback.format_exc()); out("ERROR", e)
LOG.close(); os._exit(0)
