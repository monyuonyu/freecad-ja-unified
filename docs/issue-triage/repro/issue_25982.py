# Issue 25982: Sketch001 takes Binder.Face8 as external geometry; Pad of it fails "Wire is not closed".
# Also checks the suspected cause: the straight edge's 3D curve end (curve.Value(last)) differs
# from its vertex point, and projectLine() in SketchObjectExternal.cpp uses the curve value.
import os
import FreeCAD as App, Part
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/25982/x_partdesign_external_face_wire_not_closed/partdesign_external_face_wire_not_closed.FCStd")
d.recompute()
pad_ok = d.Pad.isValid()
print("Pad status:", d.Pad.getStatusString())
face = d.Binder.Shape.Face8
worst = 0.0
for e in face.Edges:
    if isinstance(e.Curve, Part.Line):
        c0 = e.valueAt(e.FirstParameter); c1 = e.valueAt(e.LastParameter)
        v0 = e.Vertexes[0].Point; v1 = e.Vertexes[-1].Point
        g = min(max((c0 - v0).Length, (c1 - v1).Length), max((c0 - v1).Length, (c1 - v0).Length))
        worst = max(worst, g)
print("max gap between line-curve end and its vertex in Face8: %.3e mm" % worst)
if not pad_ok:
    print("REPRODUCED: Pad fails (%s); line end vs vertex gap %.2e" % (d.Pad.getStatusString(), worst))
else:
    print("NOT_REPRODUCED: Pad succeeds")
