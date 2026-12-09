# Issue 16012: Sketcher setDatum on a constraint that other constraints follow through expressions
# (Constraints[18] = Constraints[6], Constraints[8] = Constraints[6] * 2) fails with the misleading
# message "Invalid constraint index: 6" although the index is valid. The GUI double-click datum edit
# calls Sketch.setDatum(6, ...) the same way. Uses the attached ExpressionSourceBug.FCStd.
import FreeCAD, os
p = os.environ["TRIAGE_DL"] + "/16012/ExpressionSourceBug.FCStd"
d = FreeCAD.openDocument(p)
sk = d.getObject("Sketch002")
d.recompute()
msgs = []
for v in (4.0, 3.0, 5.0, 3.5):
    try:
        sk.setDatum(6, FreeCAD.Units.Quantity("%g mm" % v))
        d.recompute()
        msgs.append("%g ok (c8=%g c18=%g)" % (v, sk.Constraints[8].Value, sk.Constraints[18].Value))
    except Exception as e:
        msgs.append("%g error: %s" % (v, e))
for m in msgs:
    print(m)
if any("Invalid constraint index" in m for m in msgs):
    print("REPRODUCED: setDatum on a valid index reports 'Invalid constraint index'")
else:
    print("NOT_REPRODUCED")
