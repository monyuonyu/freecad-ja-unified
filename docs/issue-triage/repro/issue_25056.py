# Issue 25056: Shape From Mesh with "Sew shape" produces degenerate edges.
import os
import FreeCAD as App, Part, Mesh
F = os.environ.get("TRIAGE_PILOT", ".") + "/b2_2/dl/25056/SewShapeDegenerateEdges.FCStd.FCStd"
doc = App.openDocument(F)
meshes = [o for o in doc.Objects if o.isDerivedFrom("Mesh::Feature")]
print("mesh objects:", [(m.Name, m.Mesh.CountFacets) for m in meshes])
m = meshes[0].Mesh
res = {}
for sew in (False, True):
    s = Part.Shape()
    s.makeShapeFromMesh(m.Topology, 0.1, sew)
    deg = sum(1 for e in s.Edges if len(e.Vertexes) < 2)
    res[sew] = deg
    print("sew=%s faces=%d edges=%d edges<2 vertices=%d isValid=%s" % (sew, len(s.Faces), len(s.Edges), deg, s.isValid()))
if res[True] > 0 and res[False] == 0:
    print("REPRODUCED: sewing creates degenerate edges")
else:
    print("NOT_REPRODUCED")
