# Issue 22663: expression reading a sketch constraint name (Sketch.Constraints[0].Name) in a property;
# renaming the constraint afterwards fails / loses the name.
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("i22663")
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
sk.addGeometry(Part.LineSegment(App.Vector(0,0,0), App.Vector(10,0,0)))
sk.addConstraint(Sketcher.Constraint("DistanceX", 0, 1, 0, 2, 10))
sk.renameConstraint(0, "Nname")
doc.recompute()
ss = doc.addObject("Spreadsheet::Sheet", "Spreadsheet")
ss.set("A1", "=Sketch.Constraints[0].Name")
f = doc.addObject("App::FeaturePython", "Holder")
f.addProperty("App::PropertyString", "Text")
problems = []
try:
    f.setExpression("Text", "Sketch.Constraints[0].Name")
except Exception as e:
    problems.append("setExpression on property failed: %r" % e)
doc.recompute()
print("spreadsheet A1 =", repr(ss.get("A1")), "property Text =", repr(f.Text), "Holder state", f.State)
if f.Text != "Nname":
    problems.append("property expression did not give the constraint name")
try:
    sk.renameConstraint(0, "Other")
    doc.recompute()
    print("after rename: constraint name", repr(sk.Constraints[0].Name), "Text", repr(f.Text), "A1", repr(ss.get("A1")))
    print("expressions:", f.ExpressionEngine, ss.ExpressionEngine if hasattr(ss, "ExpressionEngine") else "")
    if sk.Constraints[0].Name != "Other":
        problems.append("rename did not stick (name is %r)" % sk.Constraints[0].Name)
except Exception as e:
    problems.append("rename failed: %r" % e)
print("REPRODUCED: " + "; ".join(problems) if problems else "NOT_REPRODUCED")
