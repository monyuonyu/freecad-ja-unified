# Issue 18604: setGroupOfProperty inside a transaction is not recorded; undo reverts the earlier addProperty.
import FreeCAD
doc = FreeCAD.newDocument("t")
doc.UndoMode = 1
o = doc.addObject("App::FeaturePython", "Transact")
doc.openTransaction("make prop"); o.addProperty("App::PropertyPythonObject", "p", "g1"); doc.commitTransaction()
doc.openTransaction("change group"); o.setGroupOfProperty("p", "g2"); doc.commitTransaction()
print("undo names:", doc.UndoNames)
doc.undo()
has = hasattr(o, "p")
grp = o.getGroupOfProperty("p") if has else None
print("after undo: has prop =", has, " group =", grp)
if not has or grp != "g1":
    print("REPRODUCED: undo after group change did not restore group (prop present=%s group=%s)" % (has, grp))
else:
    print("NOT_REPRODUCED")
