# Issue 18555: CAM holding tags go missing at some ramp angles; tarman3 traced it to Part's
# Shape.common() returning an empty result for the tag solid and the path shell (common_issue.FCStd).
# Opens the file, computes shell.Shape.common(tag.Shape) and also checks the inputs and the
# alternative BOP routes (generalFuse / section) to see whether the overlap really exists.
import os, FreeCAD, Part
path = os.path.join(os.environ["TRIAGE_DL"], "18555", "common_issue.FCStd")
doc = FreeCAD.openDocument(path)
tag = doc.getObject("tag").Shape
shell = doc.getObject("shell").Shape
print("tag", tag.ShapeType, "valid", tag.isValid(), "vol", round(tag.Volume, 4), "bbox", tag.BoundBox)
print("shell", shell.ShapeType, "valid", shell.isValid(), "faces", len(shell.Faces), "area", round(shell.Area, 4), "bbox", shell.BoundBox)
c = shell.common(tag)
print("common faces", len(c.Faces), "area", round(c.Area, 6))
sec = shell.section(tag)
print("section edges", len(sec.Edges))
inter = tag.BoundBox.intersected(shell.BoundBox) if tag.BoundBox.intersect(shell.BoundBox) else None
print("bbox overlap", inter)
# does any shell face lie partly inside the tag? sample face centers
inside = 0
for f in shell.Faces:
    u0, u1, v0, v1 = f.ParameterRange
    N = 120
    for i in range(1, N):
        for j in range(1, N):
            p = f.valueAt(u0 + i / N * (u1 - u0), v0 + j / N * (v1 - v0))
            if f.isInside(p, 1e-7, True) and tag.isInside(p, 1e-7, False):
                inside += 1
print("tag solids", len(tag.Solids), [round(s.Volume,3) for s in tag.Solids])
print("distToShape", round(shell.distToShape(tag)[0], 6))
print("sample points of the shell strictly inside the tag", inside)
if inside and len(c.Faces) == 0:
    print("REPRODUCED: common() is empty although the shell passes through the tag")
elif len(c.Faces) == 0:
    print("NOT_REPRODUCED(?): common() empty but no shell point found inside the tag")
else:
    print("NOT_REPRODUCED: common() returns", len(c.Faces), "faces")
