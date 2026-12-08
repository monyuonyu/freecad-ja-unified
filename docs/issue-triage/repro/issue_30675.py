# Issue 30675: points of a sketch (sketch point geometry) are not written to DXF. Export the reporter's
# sketches with the default C++ DXF writer (Import.writeDXFObject, as importDXF.export does) and count
# the POINT entities in the file.
import FreeCAD, os, tempfile, Import
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "30675", "straight punch 30 deg.FCStd"))
doc.recompute()
sks = [o for o in doc.Objects if o.TypeId == "Sketcher::SketchObject"]
npts = 0
for s in sks:
    pts = [g for g in s.Geometry if g.TypeId == "Part::GeomPoint"]
    print(s.Name, s.Label, "geometries", len(s.Geometry), "points", len(pts), "shape vertexes", len(s.Shape.Vertexes))
    npts += len(pts)
out = os.path.join(tempfile.mkdtemp(), "out.dxf")
Import.writeDXFObject(sks, out, 14, False)
lines = [l.strip() for l in open(out, encoding="latin-1").read().splitlines()]
ents = [lines[i + 1] for i in range(len(lines) - 1) if lines[i] == "0"]
from collections import Counter
print("entities:", Counter(ents))
n = ents.count("POINT")
print("sketch points %d, DXF POINT entities %d" % (npts, n))
print("REPRODUCED (no POINT written)" if npts and n == 0 else "NOT_REPRODUCED")
