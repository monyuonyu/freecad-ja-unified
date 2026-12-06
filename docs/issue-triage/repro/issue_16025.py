# Issue 16025: PartDesign Boolean using a Link to its own Body (cyclic) -> crash on undo.
# Headless approximation: build the cycle via script inside an undo transaction, recompute, then undo.
import FreeCAD as App
doc = App.newDocument("i16025")
doc.UndoMode = 1
body = doc.addObject("PartDesign::Body", "Body")
box = body.newObject("PartDesign::AdditiveBox", "Box")
doc.recompute()
link = doc.addObject("App::Link", "Link"); link.LinkedObject = body
link.Placement.Base = App.Vector(5, 0, 0)
doc.recompute()
doc.openTransaction("Boolean")
try:
    bl = body.newObject("PartDesign::Boolean", "Boolean")
    bl.addObject(link) if hasattr(bl, "addObject") else None
except Exception as e:
    print("building boolean raised:", repr(e))
doc.commitTransaction()
try:
    doc.recompute()
except Exception as e:
    print("recompute raised:", repr(e))
print("Boolean state:", doc.getObject("Boolean").State if doc.getObject("Boolean") else None)
print("undo..."); doc.undo(); print("undo returned")
print("redo..."); doc.redo(); print("redo returned")
doc.undo()
print("NOT_REPRODUCED (no crash in headless approximation; the GUI task-panel path was not exercised)")
