# Issue 21702: PartDesign SubShapeBinder with Offset and JoinType Tangent or Intersection fails when
# the sketch has two separate squares (Arc works). Check: the reporter's file, recompute the Binder
# with each JoinType and see whether the shape is valid and has two offset faces/wires.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/21702/subshapebinder_offset_issue.FCStd")
bd = doc.Binder
print("Offset", bd.Offset, "JoinType", bd.Offset and bd.OffsetJoinType, "Fill", bd.OffsetFill)
res = {}
for jt in ("Arc", "Tangent", "Intersection"):
    bd.OffsetJoinType = jt
    bd.touch(); doc.recompute()
    s = bd.Shape
    st = bd.State
    res[jt] = (s.isNull(), len(s.Wires) if not s.isNull() else 0, st)
    print(jt, "null=%s wires=%d state=%s" % res[jt])
bad = [jt for jt in ("Tangent", "Intersection") if res[jt][0] or "Invalid" in res[jt][2] or res[jt][1] != res["Arc"][1]]
if bad:
    print("REPRODUCED: offset fails for", bad, "while Arc gives", res["Arc"][1], "wires")
else:
    print("NOT_REPRODUCED: all join types give", res["Arc"][1], "wires")
