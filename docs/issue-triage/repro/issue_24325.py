# Issue 24325: Sketch140 (made by Sketcher Offset of an external arc slot) reports a partially
# redundant constraint. Checks the attached file only (the offset tool itself is a GUI handler).
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b21_24325/doc.FCStd")
s = d.getObject("Sketch140")
s.solve()
print("constraints:", [(i, c.Type, c.First, c.FirstPos, c.Second, c.SecondPos) for i, c in enumerate(s.Constraints, 1)])
print("redundant", s.RedundantConstraints, "partially redundant", s.PartiallyRedundantConstraints)
if s.PartiallyRedundantConstraints or s.RedundantConstraints:
    print("REPRODUCED: the offset sketch has (partially) redundant constraints")
else:
    print("NOT_REPRODUCED")
