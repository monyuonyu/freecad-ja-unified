# Issue 19374: objects of a Draft layer cannot be selected in the tree when the layer
# container is inside a Std_Part ("Sub-object ... not found"). Run in the GUI (xvfb).
# Selects the box's item below Part > LayerContainer > Layer in the tree and looks at what
# the selection got (the tree builds the selection path in DocumentObjectItem::getSubName).
import os, traceback
import FreeCAD as App, FreeCADGui as Gui
from PySide import QtCore, QtWidgets
out = []
def events(ms=100):
    loop = QtCore.QEventLoop(); QtCore.QTimer.singleShot(ms, loop.quit); loop.exec_()
def go():
    try:
        Gui.activateWorkbench("DraftWorkbench"); events(300)
        from draftmake.make_layer import make_layer
        doc = App.newDocument("L19374"); Gui.setActiveDocument(doc.Name)
        box = doc.addObject("Part::Box", "Box")
        layer = make_layer("Layer19374"); layer.Proxy.addObject(layer, box)
        cont = layer.getParentGroup()
        part = doc.addObject("App::Part", "Part"); part.addObject(cont)
        doc.recompute(); events(300)
        out.append("part.hasObject(layer)=%s part.hasObject(box)=%s" % (part.hasObject(layer), part.hasObject(box)))
        # model indexes: the Python wrappers of the tree's items do not survive here
        path = [doc.Label, part.Label, cont.Label, layer.Label, box.Label]
        def walk(model, labels):
            index = QtCore.QModelIndex()
            for label in labels:
                index = next((model.index(r, 0, index) for r in range(model.rowCount(index))
                              if model.index(r, 0, index).data() == label), None)
                if index is None:
                    return None
            return index
        tree = index = None
        for t in Gui.getMainWindow().findChildren(QtWidgets.QTreeWidget):
            if not t.inherits("Gui::TreeWidget"):
                continue
            for depth in range(1, len(path)):
                i = walk(t.model(), path[:depth])
                if i is None:
                    break
                t.expand(i); events(50)
            i = walk(t.model(), path)
            if i is not None:
                tree, index = t, i
        if index is None:
            out.append("ERROR: no tree item for the box below the layer in the part")
        else:
            tree.clearSelection(); Gui.Selection.clearSelection()
            tree.selectionModel().select(index, QtCore.QItemSelectionModel.Select | QtCore.QItemSelectionModel.Rows)
            events(300)
            sel = [(s.Object.Name, s.SubElementNames) for s in Gui.Selection.getSelectionEx("", 0)]
            out.append("selection after clicking the box in the tree: %s" % sel)
            if [s[0] for s in sel] != [box.Name]:
                out.append("REPRODUCED: selecting the layer's object inside the Part in the tree selects nothing")
            else:
                out.append("NOT_REPRODUCED: the box is selected")
    except Exception:
        out.append("ERROR " + traceback.format_exc())
    open("/tmp/b30_out.txt", "w").write("\n".join(out))
    os._exit(0)
QtCore.QTimer.singleShot(2000, go)
