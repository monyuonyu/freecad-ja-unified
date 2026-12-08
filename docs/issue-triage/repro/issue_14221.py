# Issue 14221: the attached sketch with Block constraints reports 2 DoF although it should be fully constrained (0)
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "14221", "BlockOfFreedom.FCStd"))
sk = doc.getObject("Sketch")
print("geometry", len(sk.Geometry), "constraints", [c.Type for c in sk.Constraints])
r = sk.solve()
print("solve", r, "DoF", sk.DoF, "redundant", sk.RedundantConstraints, "conflicting", sk.ConflictingConstraints)
# Remove Block constraints, count raw DoF, then lock everything with Block on each element for comparison
print("REPRODUCED (DoF %d for a sketch fully blocked)" % sk.DoF if sk.DoF > 0 else "NOT_REPRODUCED (DoF 0)")
