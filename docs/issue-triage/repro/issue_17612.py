# Issue 17612: PartDesign SubShapeBinder offset crashes in OCC (MAT_ListOfBisector::Current inside
# BRepOffsetAPI_MakeOffset) when the Offset of "Binder_ada" goes -2 -> 0 -> -2.
# Check: do the same three recomputes in FreeCADCmd. If the process dies, no verdict line is printed
# (the wrapper's exit code shows the crash); otherwise report whether the offset failed or worked.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/17612/WT32S3-86S-Solar1.FCStd")
b = doc.getObjectsByLabel("Binder_ada")[0]
doc.recompute()
areas = []
for v in (-2.0, 0.0, -2.0):
    b.Offset = v
    doc.recompute()
    a = sum(f.Area for f in b.Shape.Faces) if not b.Shape.isNull() else -1
    print("Offset %g: state %s, faces %d, area %.3f, valid %s" % (v, b.State, len(b.Shape.Faces), a, b.Shape.isValid() if not b.Shape.isNull() else None))
    areas.append(a)
print("NOT_REPRODUCED: no crash after Offset -2 -> 0 -> -2 (areas %s)" % ", ".join("%.3f" % a for a in areas))
