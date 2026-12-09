# Issue 21699: PartDesign AdditivePipe along a path of straight segments fails (empty result),
# and reopening the file reports an expression restore error.
import FreeCAD as App, os
F = os.environ.get("TRIAGE_PILOT", ".") + "/b3_1/files/21699/netcuptrellis.FCStd"
d = App.openDocument(F)
for o in d.Objects: o.touch()
d.recompute()
p = d.getObject("AdditivePipe")
print("Transition", p.Transition, "Mode", p.Mode, "| pipe solids", len(p.Shape.Solids), "status", repr(p.getStatusString()))
print("Sketch005 expressions after load:", d.getObject("Sketch005").ExpressionEngine)
failed = len(p.Shape.Solids) == 0
silent = failed and p.getStatusString() == "Valid"
status = p.getStatusString()
res = {}
for t in ("Transformed", "Right corner", "Round corner"):
    p.Transition = t; d.recompute(); res[t] = (len(p.Shape.Solids), p.getStatusString())
print("by transition:", res)
# The bug kept here is the silent failure: the pipe (Transformed) can't make a solid of a path
# that sweeps the profile through itself, but it must say so instead of emptying the Body.
if silent: print("REPRODUCED: pipe gives no solid and reports no error (silent)")
elif failed: print("NOT_REPRODUCED: the pipe reports its failure (%s) instead of emptying the Body silently" % status)
else: print("NOT_REPRODUCED: pipe makes a solid")
