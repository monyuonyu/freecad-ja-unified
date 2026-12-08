# Issue 19374: objects of a Draft layer cannot be selected in the tree when the layer
# container is inside a Std_Part ("Sub-object ... not found"). Run in the GUI (xvfb).
# Driving the tree items from PySide was unreliable here (items reported deleted), so this
# feeds Gui.Selection the same path the tree builds for Part > LayerContainer > Layer > Box
# (Tree.cpp DocumentObjectItem::getSubName passes non-group parents through below a Part).
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
out = []
try:
    Gui.activateWorkbench("DraftWorkbench")
    from draftmake.make_layer import make_layer
    doc = App.newDocument("L19374"); Gui.setActiveDocument(doc.Name)
    box = doc.addObject("Part::Box", "Box")
    layer = make_layer("Layer19374"); layer.Proxy.addObject(layer, box)
    cont = layer.getParentGroup()
    part = doc.addObject("App::Part", "Part"); part.addObject(cont)
    doc.recompute(); Gui.updateGui()
    out.append("part.hasObject(layer)=%s part.hasObject(box)=%s" % (part.hasObject(layer), part.hasObject(box)))
    sub = "%s.%s.%s." % (cont.Name, layer.Name, box.Name)
    out.append("part.getSubObject(%r) -> %s" % (sub, part.getSubObject(sub)))
    Gui.Selection.clearSelection()
    Gui.Selection.addSelection(doc.Name, part.Name, sub)
    sel = [s.Object.Name for s in Gui.Selection.getSelectionEx("", 0)]
    out.append("selection with the tree's path: %s" % sel)
    if sel != [box.Name]:
        out.append("REPRODUCED: the path the tree builds for the layer's object inside the Part does not resolve; nothing is selected")
    else:
        out.append("NOT_REPRODUCED: the box is selected")
except Exception:
    out.append("ERROR " + traceback.format_exc())
open("/tmp/b30_out.txt", "w").write("\n".join(out))
os._exit(0)
