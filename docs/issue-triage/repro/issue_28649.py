# Issue 28649: PartDesign SubShapeBinder with a positive Offset shrinks a circle instead of growing it
# (regression from 1.0). The reporter's Binder001 binds Binder (Face3 of a cylinder, r=10 mm... the
# second binder's face is r=5) with Offset=+5: it should become larger, not smaller.
# Check: recompute, compare the bound face's area with the source face; also compare Face.makeOffset2D
# of the face as stored and of the same face with Orientation reset (the wires taken by
# makeElementOffset2D lose the face's orientation).
import os, FreeCAD, Part
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/28649/fc1.1-broke.FCStd")
doc.recompute()
src = doc.Binder.Shape.Faces[0]
b = doc.Binder001
print("Binder face area %.3f orientation %s; Binder001 Offset %s face area %.3f" % (
    src.Area, src.Orientation, b.Offset, b.Shape.Faces[0].Area))
f = src.copy()
for orient in ("Forward", "Reversed"):
    g = f.copy(); g.Orientation = orient
    try:
        o = g.makeOffset2D(5.0, 0, False, False, False)
        print("  makeOffset2D(+5) of the face with Orientation=%s: area %.3f" % (orient, o.Faces[0].Area if o.Faces else -1))
    except Exception as e:
        print("  makeOffset2D failed", orient, e)
grew = b.Shape.Faces[0].Area > src.Area if b.Offset > 0 else None
if b.Offset > 0 and not grew:
    print("REPRODUCED: Offset=+%g made the face smaller (%.3f -> %.3f)" % (b.Offset, src.Area, b.Shape.Faces[0].Area))
else:
    print("NOT_REPRODUCED: Offset=+%g made the face larger (%.3f -> %.3f)" % (b.Offset, src.Area, b.Shape.Faces[0].Area))
