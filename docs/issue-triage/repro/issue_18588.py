# Issue 18588: a Mirrored of subtractive helices fails to remove material in places.
# Check: the mirrored cut must remove as much material as the helices it mirrors.
import os
import FreeCAD, time
t0 = time.time()
doc = FreeCAD.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b42/18588/InfinityAchse_002a.FCStd")
doc.recompute()
print("recompute %.1fs" % (time.time() - t0))
for o in doc.Objects:
    if o.TypeId.startswith("PartDesign::") and hasattr(o, "Shape") and not o.Shape.isNull():
        print(o.Name, o.TypeId, "valid", o.isValid(), "shapeValid", o.Shape.isValid(), "vol %.4f" % o.Shape.Volume)
cyl = doc.Cylinder.Shape.Volume
h2 = doc.SubtractiveHelix001.Shape.Volume
m = doc.Mirrored.Shape.Volume
removed_by_helices = cyl - h2
removed_by_mirror = h2 - m
print("removed by helices %.4f, removed by mirror %.4f, mirror originals %s" % (removed_by_helices, removed_by_mirror, [o.Name for o in doc.Mirrored.Originals]))
# The mirror of the helices removes the mirrored copy; overlaps with the originals are possible,
# so compare with the volume the mirrored tool really overlaps: rebuild by hand
import Part
mirror_plane = doc.Mirrored.MirrorPlane
print("mirror plane", mirror_plane)
if not doc.Mirrored.Shape.isValid() or removed_by_mirror < 0.5 * removed_by_helices:
    print("REPRODUCED: Mirrored shape valid=%s; mirror removed %.4f vs helices %.4f" % (doc.Mirrored.Shape.isValid(), removed_by_mirror, removed_by_helices))
else:
    print("NOT_REPRODUCED (by volume): mirror removed %.4f vs helices %.4f" % (removed_by_mirror, removed_by_helices))
