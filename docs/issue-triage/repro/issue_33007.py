# Issue 33007 (PR 33030): Part.sortEdges reverses an edge by rebuilding it from BRep_Tool::Curve
# (new vertices, no edge location) instead of TopoDS_Edge::Reversed(), so Part.Wire of its result
# differs from Part.Wire of Part.getSortedClusters for the same edges.
# Check: the issue's steps on its file (offset of an extruded discretized wire, top and bottom edges),
# compare the wire from sortEdges with the one from getSortedClusters. Vertical edges are filtered by
# their end points instead of the CAM helper Path.Geom.isVertical.
import os, FreeCAD, Part
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/33007/sortEdges_Issue.fcstd")
shape = doc.getObject("ProcessShape_1_production002").Shape
names = ('Edge48', 'Edge19', 'Edge21', 'Edge23', 'Edge17', 'Edge15', 'Edge7', 'Edge3')
edges = [shape.getElement(n) for n in names]
wire = Part.Wire(Part.sortEdges(edges)[0])
ps = wire.discretize(Deflection=0.01)
wd = Part.Wire([Part.makeLine(ps[i], ps[i + 1]) for i in range(len(ps) - 1)])
wall = wd.extrude(FreeCAD.Vector(0, 0, 10))
off = wall.makeOffsetShape(2.5, tolerance=0.01, join=2)
def vertical(e):
    a, b = e.Vertexes[0].Point, e.Vertexes[-1].Point
    return abs(a.x - b.x) < 1e-6 and abs(a.y - b.y) < 1e-6 and abs(a.z - b.z) > 1e-6
eo = [e for e in off.Edges if not vertical(e)]
s1 = Part.sortEdges(eo); s2 = Part.getSortedClusters(eo)
print("sortEdges", [len(x) for x in s1], "getSortedClusters", [len(x) for x in s2])
def mk(x):
    try:
        w = Part.Wire(x); return w, len(w.Edges), w.Length, w.isClosed()
    except Exception as ex:
        return None, 0, -1, False
w1, n1, l1, c1 = mk(s1[0]); w2, n2, l2, c2 = mk(s2[0])
print("wire from sortEdges: edges %d length %.4f closed %s" % (n1, l1, c1))
print("wire from getSortedClusters: edges %d length %.4f closed %s" % (n2, l2, c2))
if n1 != n2 or abs(l1 - l2) > 1e-6 or c1 != c2:
    print("REPRODUCED: Part.Wire(sortEdges) differs from Part.Wire(getSortedClusters)")
else:
    print("NOT_REPRODUCED: both wires are the same")
