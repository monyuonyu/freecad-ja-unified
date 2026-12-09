# Issue 34687: Attachment mode ThreePointsPlane with two edges that share a vertex fails with
# "some of 3 points are coincident" (or "collinear") although the two edges define a plane.
# CLI. For each pair of box edges that share a vertex (in both orders) the attacher must give a plane
# that contains both edges.
import FreeCAD as App, Part, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.newDocument("T34687")
box = doc.addObject("Part::Box", "Box")
box.Length, box.Width, box.Height = 10, 20, 30
doc.recompute()
edges = box.Shape.Edges
fail = []
count = 0
for i, a in enumerate(edges):
    for j, b in enumerate(edges):
        if i == j:
            continue
        if not any(va.Point.isEqual(vb.Point, 1e-7) for va in a.Vertexes for vb in b.Vertexes):
            continue
        count += 1
        att = Part.AttachEngine("Attacher::AttachEngine3D")
        att.Mode = "ThreePointsPlane"
        att.References = [(box, "Edge%d" % (i + 1)), (box, "Edge%d" % (j + 1))]
        try:
            pl = att.calculateAttachedPlacement(App.Placement())
            n = pl.Rotation.multVec(App.Vector(0, 0, 1))
            da = a.Vertexes[1].Point - a.Vertexes[0].Point
            db = b.Vertexes[1].Point - b.Vertexes[0].Point
            if abs(n.dot(da)) > 1e-7 or abs(n.dot(db)) > 1e-7:
                fail.append((i + 1, j + 1, "wrong plane"))
        except Exception as e:
            fail.append((i + 1, j + 1, str(e).split(":")[-1].strip()))
P("edge pairs sharing a vertex", count, "failed", len(fail), fail[:4])
P("REPRODUCED: ThreePointsPlane fails for edges sharing a vertex" if fail else "NOT_REPRODUCED: all pairs give the plane of the two edges")
os._exit(0)
