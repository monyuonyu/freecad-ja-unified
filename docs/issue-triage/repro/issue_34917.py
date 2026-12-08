# Issue 34917: Sketcher "Make Internals" (InternalShape) misses enclosed regions when circles and
# line segments intersect: the reporter's sketch (5 circles, 6 lines) has 12 regions, FreeCAD gives 6.
# Check: count InternalShape faces after recompute, and compare with the faces a general fuse
# (BOPAlgo splitter equivalent) of the sketch edges makes.
import os, FreeCAD, Part
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/34917/robocon.FCStd")
s = doc.Sketch
s.touch(); doc.recompute()
print("InternalFaceVersion", getattr(s, "_InternalFaceVersion", None), "MakeInternals", getattr(s, "MakeInternals", None))
n = len(s.InternalShape.Faces)
edges = s.Shape.Edges
gf = edges[0].generalFuse(edges[1:])[0] if len(edges) > 1 else Part.Compound(edges)
faces = []
try:
    faces = Part.makeFace(gf.Edges, "Part::FaceMakerBullseye").Faces
except Exception as e:
    print("bullseye failed", e)
# Region count from the planar arrangement: E - V + 1 + components (Euler, connected graph -> E - V + 1)
V = len(gf.Vertexes); E = len(gf.Edges)
regions = E - V + 1
print("InternalShape faces %d, arrangement edges %d vertices %d -> bounded regions %d" % (n, E, V, regions))
for f in s.InternalShape.Faces:
    print("  face area %.3f wires %d" % (f.Area, len(f.Wires)))
if n < regions:
    print("REPRODUCED: %d internal faces, %d enclosed regions" % (n, regions))
else:
    print("NOT_REPRODUCED: %d internal faces for %d regions" % (n, regions))
