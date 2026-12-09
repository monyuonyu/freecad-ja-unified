# Issue 24110: after deleting a TechDraw dimension and undoing, the dimension shows up
# under the Page in the tree instead of under its View. GUI (xvfb).
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtWidgets
OUT = os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/tmp/out_24110.txt"
out = open(OUT, "w")
def p(*a):
    out.write(" ".join(str(x) for x in a) + "\n"); out.flush()
def tree_parent(label):
    res = []
    for tw in Gui.getMainWindow().findChildren(QtWidgets.QTreeWidget):
        for it in tw.findItems(label, __import__("PySide").QtCore.Qt.MatchExactly | __import__("PySide").QtCore.Qt.MatchRecursive, 0):
            par = it.parent()
            res.append(par.text(0) if par is not None else None)
    return res
try:
    import os
    Gui.activateWorkbench("TechDrawWorkbench")
    doc = App.newDocument("t")
    doc.UndoMode = 1
    box = doc.addObject("Part::Box", "Box")
    page = doc.addObject("TechDraw::DrawPage", "Page")
    tpl = doc.addObject("TechDraw::DrawSVGTemplate", "Template")
    tpl.Template = os.path.join(App.getResourceDir(), "Mod/TechDraw/Templates/ISO/A4_Landscape_blank.svg")
    page.Template = tpl
    v = doc.addObject("TechDraw::DrawViewPart", "View"); v.Source = [box]; page.addView(v)
    doc.recompute(); Gui.updateGui()
    doc.openTransaction("dim")
    d = doc.addObject("TechDraw::DrawViewDimension", "Dimension")
    d.Type = "Distance"; d.References2D = [(v, "Edge0")]
    page.addView(d)
    doc.commitTransaction()
    doc.recompute(); Gui.updateGui()
    # expand all
    for tw in Gui.getMainWindow().findChildren(QtWidgets.QTreeWidget):
        tw.expandAll()
    Gui.updateGui()
    p("after create: Dimension tree parent:", tree_parent("Dimension"))
    # delete like the GUI does
    Gui.Selection.clearSelection(); Gui.Selection.addSelection(doc.Name, "Dimension")
    Gui.runCommand("Std_Delete", 0); Gui.updateGui()
    p("after delete: exists", doc.getObject("Dimension") is not None, "undo names", doc.UndoNames)
    doc.undo(); Gui.updateGui()
    for tw in Gui.getMainWindow().findChildren(QtWidgets.QTreeWidget):
        tw.expandAll()
    Gui.updateGui()
    a = tree_parent("Dimension")
    p("after undo: exists", doc.getObject("Dimension") is not None, "tree parent:", a)
    if a and "Page" in a and "View" not in a:
        p("REPRODUCED: restored dimension sits under Page, not under View")
    elif a and "View" in a:
        p("NOT_REPRODUCED: dimension under View after undo")
    else:
        p("UNCLEAR: could not find the dimension in the tree")
except Exception:
    import traceback; p(traceback.format_exc())
out.close()
for dn in list(App.listDocuments()):
    App.closeDocument(dn)
Gui.getMainWindow().close()
print(open(OUT).read())
