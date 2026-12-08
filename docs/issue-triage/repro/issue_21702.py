# Issue 21702: PartDesign SubShapeBinder with Offset and JoinType Tangent or Intersection fails when
# the sketch has two separate squares (Arc works). Check: the reporter's file, recompute the Binder
# with each JoinType and see whether the result grew by the offset (a failure keeps the squares).
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/21702/subshapebinder_offset_issue.FCStd")
bd = doc.Binder
print("Offset", bd.Offset, "JoinType", bd.Offset and bd.OffsetJoinType, "Fill", bd.OffsetFill)
res = {}
for jt in ("Arcs", "Tangent", "Intersection"):
    bd.OffsetJoinType = jt
    bd.touch(); doc.recompute()
    s = bd.Shape
    st = bd.State
    bb = s.BoundBox
    res[jt] = (s.isNull(), len(s.Wires) if not s.isNull() else 0, round(bb.XLength, 3), round(bb.YLength, 3), st)
    print(jt, "null=%s wires=%d bbox %.3f x %.3f state=%s" % res[jt])
# A failed offset leaves the un-offset squares (the error is only logged), so compare the extents
src = doc.Sketch.Shape.BoundBox
print("sketch bbox %.3f x %.3f" % (src.XLength, src.YLength))
bad = [jt for jt in ("Tangent", "Intersection") if res[jt][0] or "Invalid" in res[jt][4] or abs(res[jt][2] - src.XLength) < 1e-6]
if bad:
    print("REPRODUCED: offset fails for", bad, "while Arcs gives", res["Arcs"][1], "wires")
else:
    print("NOT_REPRODUCED: all join types give", res["Arcs"][1], "wires")
