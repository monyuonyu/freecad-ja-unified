# Issue 32285 (PR 32344): a dynamic property added with locked=True inside a transaction is not
# removed by Undo (TransactionObject::applyChn calls removeDynamicProperty, which refuses
# properties with LockDynamic), while the other changes of the same transaction are undone.
# Check (FreeCADCmd): add a locked property and change Length in one transaction, undo once;
# REPRODUCED if Length went back but the property is still there.
import FreeCAD as App

doc = App.newDocument("T")
doc.UndoMode = 1
doc.openTransaction("Create Box")
box = doc.addObject("Part::Box", "TestBox")
doc.commitTransaction()
doc.openTransaction("Add and Change Property")
box.addProperty("App::PropertyLength", "DummyLength", "DummyProperties", locked=True)
box.DummyLength = 123
box.Length = 15
doc.commitTransaction()
doc.recompute()
doc.undo()
has = "DummyLength" in box.PropertiesList
print("after undo: Length", box.Length.Value, "DummyLength present", has)
doc.redo()
print("after redo: Length", box.Length.Value, "DummyLength present", "DummyLength" in box.PropertiesList)
if has:
    print("REPRODUCED: undo reverted Length but left the locked property DummyLength")
else:
    print("NOT_REPRODUCED: undo removed the locked property too")
