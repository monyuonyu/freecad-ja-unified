# Issue 21372: a Pocket from a sketch with one circle fails on a solid made of a Revolution, a
# Groove and another Pocket. Check: recompute the reporter's file and see whether the last pocket
# (label "failing_pocket", Pocket001) is valid and removes material from the Groove's result.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/21372/Pocket_fails.FCStd")
for o in doc.Objects:
    o.touch()
doc.recompute()
p = doc.Pocket001
base = p.BaseFeature
print("pocket", p.Label, "state", p.State, "base", base.Name if base else None)
ok = False
if not p.Shape.isNull() and base and not base.Shape.isNull():
    dv = base.Shape.Volume - p.Shape.Volume
    print("valid", p.Shape.isValid(), "solids", len(p.Shape.Solids), "removed volume %.3f" % dv)
    ok = p.Shape.isValid() and dv > 1e-6 and "Invalid" not in p.State
if ok:
    print("NOT_REPRODUCED: the pocket cuts the solid")
else:
    print("REPRODUCED: the pocket fails (state %s)" % p.State)
