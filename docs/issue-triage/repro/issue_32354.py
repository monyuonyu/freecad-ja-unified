# Issue 32354: a dynamic property added to the Document inside a transaction is not undone.
# Adds "DummyBool" to a Box and to the Document in one transaction, undoes it, and checks
# whether the Document still has the property (the Box one is the control).
import FreeCAD as App
doc = App.newDocument("t32354")
doc.UndoMode = 1
doc.openTransaction("Create Box")
box = doc.addObject("Part::Box", "TestBox")
doc.commitTransaction()
doc.openTransaction("Add Property")
box.addProperty("App::PropertyBool", "DummyBool", "Base")
doc.addProperty("App::PropertyBool", "DummyBool", "Base")
doc.commitTransaction()
doc.recompute()
print("undo names", doc.UndoNames)
doc.undo()
b = "DummyBool" in box.PropertiesList
d = "DummyBool" in doc.PropertiesList
print("after 1 undo: box has", b, "doc has", d)
if d and not b:
    print("REPRODUCED the Document keeps DummyBool after undo, the Box does not")
elif not d and not b:
    print("NOT_REPRODUCED both properties are undone")
else:
    print("NOT_REPRODUCED unexpected state box", b, "doc", d)
