# Issue 21699: PartDesign AdditivePipe along a path of straight segments fails (empty result),
# and reopening the file reports an expression restore error.
import FreeCAD as App, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b3_1", "files", "21699", "netcuptrellis.FCStd")
d = App.openDocument(F)
for o in d.Objects: o.touch()
d.recompute()
p = d.getObject("AdditivePipe")
print("Transition", p.Transition, "Mode", p.Mode, "| pipe solids", len(p.Shape.Solids), "status", repr(p.getStatusString()))
print("Sketch005 expressions after load:", d.getObject("Sketch005").ExpressionEngine)
failed = len(p.Shape.Solids) == 0
silent = failed and p.getStatusString() == "Valid"
res = {}
for t in ("Transformed", "Right corner", "Round corner"):
    p.Transition = t; d.recompute(); res[t] = (len(p.Shape.Solids), p.getStatusString())
print("by transition:", res)
if failed: print("REPRODUCED: pipe gives no solid" + (" and reports no error (silent)" if silent else ""))
else: print("NOT_REPRODUCED: pipe makes a solid")
