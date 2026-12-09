# Issue 20456: STL export of the Body tip from the reporter's file has open edges (empty layers).
import FreeCAD as App, Mesh, tempfile, os
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b30_20456/klinV2.FCStd")
bodies = [o for o in d.Objects if o.TypeId == "PartDesign::Body"]
res = []
for b in bodies:
    sh = b.Shape
    print("%s: valid=%s solids=%d V=%.3f" % (b.Name, sh.isValid(), len(sh.Solids), sh.Volume))
    f = os.path.join(tempfile.mkdtemp(), "o.stl")
    Mesh.export([b], f)
    m = Mesh.Mesh(f)
    # count boundary (open) edges
    from collections import Counter
    pts = m.Topology[0]; facets = m.Topology[1]
    key = lambda p: (round(p.x, 5), round(p.y, 5), round(p.z, 5))
    ids = [key(p) for p in pts]
    c = Counter()
    for a, b2, cc in facets:
        for u, v in ((a, b2), (b2, cc), (cc, a)):
            c[tuple(sorted((ids[u], ids[v])))] += 1
    open_edges = sum(1 for k, n in c.items() if n == 1)
    print("  STL: facets %d, solid=%s, open edges %d, non-manifold %d" % (m.CountFacets, m.isSolid(), open_edges, sum(1 for n in c.values() if n > 2)))
    res.append(open_edges)
print("REPRODUCED: exported STL has open edges" if any(res) else "NOT_REPRODUCED: exported STL is closed")
# Where the open edges come from: the first feature of each body whose shape is not valid
for b in bodies:
    bad = [o.Name for o in b.Group if hasattr(o, "Shape") and not o.Shape.isNull() and o.Shape.Solids and not o.Shape.isValid()]
    print("%s: first invalid feature %s" % (b.Name, bad[:1]))
