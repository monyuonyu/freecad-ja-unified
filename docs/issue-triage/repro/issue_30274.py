# Issue 30274: PartDesign SubShapeBinder of a face bounded by a closed B-spline: a negative Offset
# (-1 in the file) fails with "Binder: failed to make 2D offset"; a positive one works.
# Check: recompute with the file's offset and with +2/-1/-3, report which values give a face.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/30274/binder_Issue.FCStd")
b = doc.Binder
res = {}
for v in (b.Offset, 2.0, -1.0, -3.0):
    b.Offset = v
    b.touch(); doc.recompute()
    ok = (not b.Shape.isNull()) and len(b.Shape.Faces) > 0
    src = doc.Pad.Shape
    area = sum(f.Area for f in b.Shape.Faces) if ok else -1
    print("Offset %g: faces %d area %.3f state %s" % (v, len(b.Shape.Faces) if not b.Shape.isNull() else 0, area, b.State))
    res[v] = area
b.Offset = 0.0; b.touch(); doc.recompute(); base = sum(f.Area for f in b.Shape.Faces)
print("Offset 0: area %.3f" % base)
bad = [v for v in (-1.0, -3.0) if not (0 < res[v] < base)]
if bad:
    print("REPRODUCED: negative offset %s does not give a smaller face (base %.3f)" % (bad, base))
else:
    print("NOT_REPRODUCED: negative offsets give smaller faces (%.3f, %.3f < %.3f)" % (res[-1.0], res[-3.0], base))
