# Issue 34794 (PR 34824): Shape.sewShape(tolerance) ignores its tolerance and always sews at 1e-6.
# Two planes 0.001 apart: sewShape(0.01) must join them into one shell.
import FreeCAD as App, Part
first = Part.makePlane(10, 10)
second = first.copy()
second.translate(App.Vector(10.001, 0, 0))
sewn = Part.Compound([first, second])
sewn.sewShape(0.01)
print("shells", len(sewn.Shells), "edges", len(sewn.Edges))
if len(sewn.Shells) == 0:
    print("REPRODUCED: sewShape(0.01) did not sew faces 0.001 apart (tolerance ignored)")
else:
    print("NOT_REPRODUCED: sewShape(0.01) made %d shell(s)" % len(sewn.Shells))
