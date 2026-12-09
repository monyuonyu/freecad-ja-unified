# Issue 29373: Part refine (removeSplitter, FreeCAD's own ModelRefine::FaceUniter) turns a clean fuse of
# two wedge prisms and an offset coplanar box into a shape with self-intersections.
# Builds the issue's synthetic case and N-wedge variants, checks the raw fuse and the refined shape with
# Shape.check(True) (BOPCheck), and compares against Part.ShapeUpgrade.UnifySameDomain (OCCT).
import FreeCAD, Part
from FreeCAD import Base

def errors(s):
    try:
        s.check(True)
        return ""
    except Exception as e:
        return str(e).strip().replace("\n", " | ")[:300]

bad = []
for n in (2, 3, 6):
    p1, p2, p3 = Base.Vector(0, 0, 0), Base.Vector(0, 1, 0), Base.Vector(0, 0, 10)
    face = Part.Face(Part.makePolygon([p1, p2, p3, p1]))
    wedge = face.extrude(Base.Vector(40, 0, 0))
    shapes = []
    for i in range(n):
        w = wedge.copy()
        w.translate(Base.Vector(0, 0, 10 * i))
        shapes.append(w)
    wall = Part.makeBox(39, 5, 10 * n, Base.Vector(1, -5, 0))
    fused = wall
    for w in shapes:
        fused = fused.fuse(w)
    e_fuse = errors(fused)
    refined = fused.removeSplitter()
    e_ref = errors(refined)
    usd = Part.ShapeUpgrade.UnifySameDomain(fused)
    usd.build()
    e_usd = errors(usd.shape())
    print(f"wedges={n}: fuse valid={fused.isValid()} errors={e_fuse!r}")
    print(f"  removeSplitter faces={len(refined.Faces)} valid={refined.isValid()} errors={e_ref!r}")
    print(f"  UnifySameDomain faces={len(usd.shape().Faces)} valid={usd.shape().isValid()} errors={e_usd!r}")
    print(f"  volume fuse={fused.Volume:.4f} refined={refined.Volume:.4f}")
    if not e_fuse and (e_ref or not refined.isValid()):
        bad.append(n)
if bad:
    print("REPRODUCED: removeSplitter introduces errors on a clean fuse for wedges", bad)
else:
    print("NOT_REPRODUCED: removeSplitter result checks clean like the fuse")
