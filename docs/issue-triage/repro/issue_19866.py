# Issue 19866: expressions bound to sketch constraints with one-letter / unit names
# (e.g. "h", "e", "m") are lost after save + reopen.
import FreeCAD as App, Part, Sketcher, tempfile, os
tmp=tempfile.mkdtemp()
fn=os.path.join(tmp,"t19866.FCStd")
doc=App.newDocument("t19866")
sk=doc.addObject('Sketcher::SketchObject','Sketch')
sk.addGeometry(Part.LineSegment(App.Vector(0,0,0),App.Vector(10,0,0)))
sk.addGeometry(Part.LineSegment(App.Vector(0,0,0),App.Vector(0,5,0)))
sh=doc.addObject('Spreadsheet::Sheet','Spreadsheet')
sh.set('A1','12'); sh.set('A2','7'); sh.set('A3','3')
names=['h','x','Width']
sk.addConstraint(Sketcher.Constraint('Distance',0,10.0)); sk.renameConstraint(0,names[0])
sk.addConstraint(Sketcher.Constraint('Distance',1,5.0)); sk.renameConstraint(1,names[1])
sk.addConstraint(Sketcher.Constraint('Angle',0,1,1,2,1.5708)); sk.renameConstraint(2,names[2])
# bind by index as the GUI constraint widget does (it uses PropertyConstraintList::makePath)
sk.setExpression('.Constraints[0]','Spreadsheet.A1')
sk.setExpression('.Constraints[1]','Spreadsheet.A2')
sk.setExpression('.Constraints[2]','Spreadsheet.A3 * 10')
doc.recompute()
before=sorted(p for p,e in sk.ExpressionEngine)
print("before save:", sk.ExpressionEngine)
doc.saveAs(fn); App.closeDocument(doc.Name)
doc=App.openDocument(fn); sk=doc.getObject('Sketch')
after=sorted(p for p,e in sk.ExpressionEngine)
print("after reopen:", sk.ExpressionEngine)
lost=[p for p in before if p not in after]
if lost:
    print("REPRODUCED: expressions lost after save/reopen:", lost)
else:
    print("NOT_REPRODUCED: all expressions kept")
