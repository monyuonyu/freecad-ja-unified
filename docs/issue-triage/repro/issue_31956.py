# Issue 31956: a sketch constraint driven by a spreadsheet alias (<<Data>>.x) loses that link after
# save and reopen when the same spreadsheet also reads a reference constraint of the sketch
# (=Sketch.Constraints.y), i.e. sketch and sheet depend on each other.
# Starts from the reporter's step-4 file, adds the reference constraint "y" and the cell
# A2 = Sketch.Constraints.y, checks the link works, saves, reopens and checks again.
import os, shutil, tempfile
import FreeCAD as App, Sketcher

src = os.path.join(os.environ["TRIAGE_DL"], "31956", "Example_LinkWorking_Step4.FCStd")
tmp = tempfile.mkdtemp()
path = os.path.join(tmp, "t31956.FCStd")
shutil.copy(src, path)
doc = App.openDocument(path)
sk = doc.getObject("Sketch"); sh = doc.getObject("Spreadsheet")
print("before: expressions", sk.ExpressionEngine)
c = Sketcher.Constraint("Distance", 0, 20.0)
idx = sk.addConstraint(c)
sk.setDriving(idx, False)
sk.renameConstraint(idx, "y")
sh.set("A2", "=Sketch.Constraints.y")
doc.recompute()
sh.set("A1", "30"); doc.recompute()
print("in session: A1=30 -> line constraint", sk.Constraints[2].Value, "A2", sh.get("A2"), "expr", sk.ExpressionEngine)
doc.save()
App.closeDocument(doc.Name)
doc = App.openDocument(path)
sk = doc.getObject("Sketch"); sh = doc.getObject("Spreadsheet")
print("after reopen: expressions", sk.ExpressionEngine)
sh.set("A1", "40"); doc.recompute()
v = sk.Constraints[2].Value
print("after reopen: A1=40 -> line constraint", v, "A2", sh.get("A2"))
for o in doc.Objects: print(" ", o.Name, o.State)
if not sk.ExpressionEngine or abs(v - 40) > 1e-6:
    print("REPRODUCED the alias link of the sketch is lost after reopen:", sk.ExpressionEngine, v)
else:
    print("NOT_REPRODUCED the alias link survives save/reopen:", v)
shutil.rmtree(tmp, ignore_errors=True)
