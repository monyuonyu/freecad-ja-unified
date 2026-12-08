# Issue 12173 (PRs 30256 / 30301, fixed upstream by #33728): an expression whose quantity is raised
# to a power, "(5 mm) ^ 2 / 1 mm", is written back without the parentheses as "5 mm ^ 2 / 1 mm";
# when read again "mm ^ 2" binds as the unit mm^2, so the value changes from 25 mm to 5 mm.
# Check: set the expression on a spreadsheet cell, save and reload the document, compare values.
# Also prints how "10 mm ^ 3 / 1 cm ^ 3" (issue 24884, cosmetic spurious parens) comes back.
import FreeCAD, os, tempfile

doc = FreeCAD.newDocument("repro")
sh = doc.addObject("Spreadsheet::Sheet", "Sheet")
sh.set("A1", "=(5 mm) ^ 2 / 1 mm")
sh.set("A2", "=10 mm ^ 3 / 1 cm ^ 3")
doc.recompute()
before = sh.get("A1")
path = os.path.join(tempfile.mkdtemp(), "r.FCStd")
doc.saveAs(path)
FreeCAD.closeDocument(doc.Name)
doc = FreeCAD.openDocument(path)
sh = doc.getObject("Sheet")
doc.recompute()
after = sh.get("A1")
print("A1 text after reload:", sh.getContents("A1"), "value before", before, "after", after)
print("A2 text after reload:", sh.getContents("A2"))
if abs(float(before) - float(after)) > 1e-9:
    print("REPRODUCED: value changed after save/reload", before, "->", after)
else:
    print("NOT_REPRODUCED: value kept", after)
