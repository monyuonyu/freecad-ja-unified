# Issue 14379: SubShapeBinder Offset on a planar face (with a hole) gives a non-planar / wrong result
import FreeCAD as App, Part, Sketcher
doc = App.newDocument("i14379")
body = doc.addObject("PartDesign::Body", "Body")
sk = body.newObject("Sketcher::SketchObject", "Sketch")
sk.AttachmentSupport = (doc.getObject("XY_Plane") or body.Origin.OriginFeatures[3], [""])
sk.MapMode = "FlatFace"
pts = [App.Vector(0,0,0), App.Vector(40,0,0), App.Vector(40,30,0), App.Vector(0,30,0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(pts[i], pts[(i+1)%4]))
sk.addGeometry(Part.Circle(App.Vector(20,15,0), App.Vector(0,0,1), 6))
doc.recompute()
pad = body.newObject("PartDesign::Pad", "Pad"); pad.Profile = sk; pad.Length = 10
doc.recompute()
# find top face
top = None
for i, f in enumerate(pad.Shape.Faces):
    if abs(f.CenterOfMass.z - 10) < 1e-6 and abs(f.normalAt(0,0).z) > 0.99:
        top = "Face%d" % (i+1)
print("top face", top, "wires", len(pad.Shape.getElement(top).Wires))
results = {}
for off in (1.0, -1.0):
    b = doc.addObject("PartDesign::SubShapeBinder", "Binder")
    b.Support = [(pad, (top,))]
    b.Offset = off
    doc.recompute()
    s = b.Shape
    zs = [v.Point.z for v in s.Vertexes]
    zspread = max(zs) - min(zs) if zs else None
    nfaces = len(s.Faces); nwires = sum(len(f.Wires) for f in s.Faces)
    area = sum(f.Area for f in s.Faces)
    exp = (40+2*off)*(30+2*off) - 3.141592653589793*(6-off)**2
    print("offset", off, "valid", s.isValid(), "faces", nfaces, "wires", nwires,
          "z-spread", zspread, "area %.3f expected %.3f" % (area, exp), "state", b.State)
    results[off] = (nfaces == 1 and nwires == 2 and zspread is not None and zspread < 1e-6 and abs(area-exp) < 0.5)
bad = [o for o, good in results.items() if not good]
print("REPRODUCED (bad offsets: %s)" % bad if bad else "NOT_REPRODUCED")
