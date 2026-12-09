# Issue 29811: a padded ring (donut) with a padded circle on top exports to STL with non-manifold
# edges (reported 4 non-manifolds when the STL is read back into the Mesh workbench).
# Opens the reporter's Donut.FCStd, checks the Body shape, exports it to STL with Mesh.export,
# reads the STL back and asks the mesh for non-manifolds / holes.
import FreeCAD as App, os, sys, tempfile
import Mesh
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "29811", "Donut.FCStd"))
doc.recompute()
body = doc.getObject("Body")
s = body.Shape
P("shape valid", s.isValid(), "solids", len(s.Solids), "faces", len(s.Faces), "closed", s.isClosed())
out = os.path.join(tempfile.mkdtemp(), "d.stl")
Mesh.export([body], out)
m = Mesh.Mesh(out)
nm = m.hasNonManifolds()
P("facets", m.CountFacets, "nonmanifold", nm, "solid", m.isSolid(),
  "selfintersect", m.hasSelfIntersections(), "invalidpts", m.hasInvalidPoints())
try:
    m2 = m.copy(); m2.removeNonManifolds(); P("facets after removeNonManifolds", m2.CountFacets)
except Exception as e:
    P("removeNonManifolds", e)
bad = nm or not m.isSolid()
P("REPRODUCED STL has non-manifold edges or is not closed" if bad else "NOT_REPRODUCED STL is a closed manifold")
