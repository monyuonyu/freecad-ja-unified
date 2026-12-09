# Issue 23189 (2nd report, RedundantConstraint.FCStd): mirroring the arc about the
# V axis with "create symmetry constraints" + "Auto remove redundants" deletes all
# constraints. Python cannot call addSymmetric(..., addSymmetryConstraints=True),
# so we mirror without constraints and add the symmetry constraints by hand, then
# run autoRemoveRedundants() like Gui/Utils.cpp tryAutoRecompute does.
import os
import FreeCAD as App, Sketcher
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/23189/x/RedundantConstraint.FCStd")
sk = doc.Sketch
n0 = len(sk.Constraints)
print("before:", n0, "constraints:", [c.Type for c in sk.Constraints])
ng = len(sk.Geometry)
sk.addSymmetric([0], -2)
new = len(sk.Geometry) - 1
print("mirrored arc geo", new)
# arc0: start(1) is on V axis, centre(3) on V axis; mirror about V swaps start/end
for p_orig, p_new in ((1, 2), (2, 1), (3, 3)):
    sk.addConstraint(Sketcher.Constraint("Symmetric", 0, p_orig, new, p_new, -2))
print("after adding symmetry:", len(sk.Constraints), "solve:", sk.solve(),
      "redundant:", list(sk.RedundantConstraints) if hasattr(sk, "RedundantConstraints") else "?",
      "partially redundant:", list(getattr(sk, "PartiallyRedundantConstraints", [])))
sk.autoRemoveRedundants(True)
left = [c.Type for c in sk.Constraints]
print("after autoRemoveRedundants:", len(left), left)
orig_left = sum(1 for c in sk.Constraints if c.Type in ("Radius", "Vertical", "PointOnObject"))
if orig_left < 5:
    print("REPRODUCED: auto-remove deleted original constraints (%d of the original kinds left)" % orig_left)
else:
    print("NOT_REPRODUCED: original constraints kept")
