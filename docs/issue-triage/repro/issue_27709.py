# Issue 27709: a sketch whose geometry is constrained to an External Projection of a SubShapeBinder does not
# follow when the binder's Offset is changed. Opens the reporter's file, changes Binder.Offset, recomputes and
# compares the binder's bounding box, the sketch's projected external geometry and the sketch's own shape.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "27709", "ExternalProjectionFail.FCStd"))
doc.recompute()
b = doc.getObject("Binder")
s = doc.getObject("Sketch003")  # the pocket sketch with two vertices projected from Binder
print("binder Offset", b.Offset, "ExternalGeometry links", [(l[0].Name, l[1]) for l in s.ExternalGeometry], flush=True)
# the projected vertices keep their own reference (ExternalGeometryExtension Ref/Flags) in the file

print("sketch state after open+recompute", s.State, "ext geo count", len(s.ExternalGeo))
def ext(s):
    return [(round(g.StartPoint.x, 3), round(g.StartPoint.y, 3)) if hasattr(g, "StartPoint") else
            (round(g.X, 3), round(g.Y, 3)) for g in s.ExternalGeo[2:]]
bb0 = b.Shape.BoundBox; e0 = ext(s); s0 = s.Shape.BoundBox
b.Offset = b.Offset.Value + 3.0 if hasattr(b.Offset, "Value") else b.Offset + 3.0
doc.recompute()
bb1 = b.Shape.BoundBox; e1 = ext(s); s1 = s.Shape.BoundBox
print("binder diag %.3f -> %.3f" % (bb0.DiagonalLength, bb1.DiagonalLength))
print("external geo", e0, "->", e1)
print("sketch diag %.3f -> %.3f state %s" % (s0.DiagonalLength, s1.DiagonalLength, s.State))
binder_moved = abs(bb1.DiagonalLength - bb0.DiagonalLength) > 1e-3
ext_moved = e0 != e1
sk_moved = abs(s1.DiagonalLength - s0.DiagonalLength) > 1e-3
if binder_moved and not (ext_moved and sk_moved):
    print("REPRODUCED (binder grew but external projection moved=%s, sketch moved=%s)" % (ext_moved, sk_moved))
else:
    print("NOT_REPRODUCED (binder moved=%s, external=%s, sketch=%s)" % (binder_moved, ext_moved, sk_moved))
