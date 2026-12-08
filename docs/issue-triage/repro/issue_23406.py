# Issue 23406 / PR 32943: Part::WireJoiner (_findClosedWiresUpdateEdges takes EdgeInfo* by value)
# fails to find closed regions that need 3 or more edges. In a sketch with MakeInternals, every
# edge of three overlapping circles bounds a face, yet WireJoiner reports them as open wires
# (the PR's test expects 0, it says the search used to report 12). Also a rectangle split by a
# cross (regions of 4 edges). Legacy sketches (_InternalFaceVersion < 2) build their faces from
# these wires and lose the faces.
# Check (FreeCADCmd): count faces and open wires of InternalShape; REPRODUCED if any of the
# closed-only cases reports open wires.
import FreeCAD as App, Part


def open_wires(sk):
    shape = sk.InternalShape
    face_wires = [w for f in shape.Faces for w in f.Wires]
    return [w for w in shape.Wires if not any(w.isSame(fw) for fw in face_wires)]


doc = App.newDocument("T")
bad = []
cases = {}
sk = doc.addObject("Sketcher::SketchObject", "Circles")
sk.MakeInternals = True
for cx, cy in ((0, 0), (8, 0), (4, 7)):
    sk.addGeometry(Part.Circle(App.Vector(cx, cy, 0), App.Vector(0, 0, 1), 10), False)
cases["three circles"] = sk
sk = doc.addObject("Sketcher::SketchObject", "Cross")
sk.MakeInternals = True
pts = [(0, 0), (10, 0), (10, 10), (0, 10)]
for i in range(4):
    a, b = pts[i], pts[(i + 1) % 4]
    sk.addGeometry(Part.LineSegment(App.Vector(a[0], a[1], 0), App.Vector(b[0], b[1], 0)))
sk.addGeometry(Part.LineSegment(App.Vector(5, 0, 0), App.Vector(5, 10, 0)))
sk.addGeometry(Part.LineSegment(App.Vector(0, 5, 0), App.Vector(10, 5, 0)))
cases["rectangle with cross"] = sk
doc.recompute()
for name, sk in cases.items():
    shp = sk.InternalShape
    nf = 0 if shp.isNull() else len(shp.Faces)
    ow = [] if shp.isNull() else open_wires(sk)
    print(name, "version", sk.getPropertyByName("_InternalFaceVersion") if "_InternalFaceVersion" in sk.PropertiesList else "?",
          "faces", nf, "open wires", len(ow))
    if ow:
        bad.append((name, nf, len(ow)))
print("REPRODUCED (closed regions reported as open wires: %s)" % bad if bad else
      "NOT_REPRODUCED (no open wires for three circles nor a rectangle with a cross)")
