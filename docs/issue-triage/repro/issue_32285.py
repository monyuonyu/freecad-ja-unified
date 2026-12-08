# Issue 32285: a locked dynamic property added inside a transaction is not removed by undo.
# Create a box (transaction 1), then add a locked property and change Length (transaction 2), undo once,
# and check that both the Length change and the added property are gone. An unlocked property is the control.
import FreeCAD as App
res = {}
for locked in (False, True):
    doc = App.newDocument("u32285")
    doc.UndoMode = 1
    doc.openTransaction("Create Box")
    box = doc.addObject("Part::Box", "TestBox")
    doc.commitTransaction()
    doc.openTransaction("Add and Change Property")
    box.addProperty("App::PropertyLength", "DummyLength", "DummyProperties", locked=locked)
    box.DummyLength = 123
    box.Length = 15
    doc.commitTransaction()
    doc.recompute()
    doc.undo()
    res[locked] = (box.Length.Value, "DummyLength" in box.PropertiesList)
    print("locked=%s after undo: Length=%s has DummyLength=%s" % (locked, res[locked][0], res[locked][1]))
    App.closeDocument(doc.Name)
if res[True][1] and not res[False][1]:
    print("REPRODUCED: undo removes an unlocked added property but keeps the locked one")
elif res[True][1]:
    print("REPRODUCED: undo keeps the added property (also unlocked)")
else:
    print("NOT_REPRODUCED: undo removes the locked property too")
