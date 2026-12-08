# Issue 24822: sketch external geometry linked to a (non-first) edge of a Draft polar array
# (non-link array) does not update when the array count changes.
import FreeCAD as App, Part, Sketcher, Draft
doc = App.newDocument("a")
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
sk.addGeometry(Part.LineSegment(App.Vector(10, 0, 0), App.Vector(20, 0, 0)))
doc.recompute()
arr = Draft.make_polar_array(sk, number=4, angle=360, center=App.Vector(0, 0, 0), use_link=False)
doc.recompute()
print("array edges:", len(arr.Shape.Edges))
sk2 = doc.addObject("Sketcher::SketchObject", "Sketch001")
sk2.Placement.Base = App.Vector(0, 0, 0)
sk2.addExternal(arr.Name, "Edge2")
sk2.addExternal(arr.Name, "Edge1")
doc.recompute()
def ext():
    # external geometry 2 and 3 in ExternalGeo are the two links (0,1 are axes)
    out = []
    for g in sk2.ExternalGeo[2:]:
        out.append((round(g.StartPoint.x, 3), round(g.StartPoint.y, 3), round(g.EndPoint.x, 3), round(g.EndPoint.y, 3)))
    return out
print("before: Edge2 of array", [(round(v.Point.x,3), round(v.Point.y,3)) for v in arr.Shape.Edge2.Vertexes], "ext", ext())
arr.NumberPolar = 6
doc.recompute()
e2 = arr.Shape.Edge2
want = sorted([(round(v.Point.x, 3), round(v.Point.y, 3)) for v in e2.Vertexes])
print("after count=6: ExternalGeometry", sk2.ExternalGeometry)
print("after: Edge2 of array", want, "ext", ext(), "sketch state", sk2.State, sk2.getStatusString())
got = ext()[0]
gotp = sorted([(got[0], got[1]), (got[2], got[3])])
if gotp != want:
    print("REPRODUCED: external geometry for Edge2 did not follow the array edge")
else:
    print("NOT_REPRODUCED: external geometry follows Edge2 after count change")
