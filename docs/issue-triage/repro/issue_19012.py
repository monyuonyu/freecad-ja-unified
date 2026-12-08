# Issue 19012: Part::Extrude of a SubShapeBinder (of a sketch) gets a different auto normal than
# Part::Extrude of the sketch itself, once the sketch is tilted more than 45 deg about X.
import FreeCAD as App, Part, Sketcher
res = {}
for ang in (30, 44, 46, 60, 120):
    d = App.newDocument("t%d" % ang)
    s = d.addObject("Sketcher::SketchObject", "Sketch")
    s.Placement = App.Placement(App.Vector(), App.Rotation(App.Vector(1,0,0), ang))
    pts = [App.Vector(0,0,0), App.Vector(20,0,0), App.Vector(20,10,0), App.Vector(0,10,0)]
    for i in range(4): s.addGeometry(Part.LineSegment(pts[i], pts[(i+1) % 4]))
    b = d.addObject("PartDesign::SubShapeBinder", "Binder"); b.Support = [(s, ("",))]
    e1 = d.addObject("Part::Extrusion", "E1"); e1.Base = s; e1.DirMode = "Normal"; e1.LengthFwd = 5; e1.Solid = True
    e2 = d.addObject("Part::Extrusion", "E2"); e2.Base = b; e2.DirMode = "Normal"; e2.LengthFwd = 5; e2.Solid = True
    d.recompute()
    sn = s.Placement.Rotation.multVec(App.Vector(0,0,1))
    res[ang] = (e1.Dir.dot(sn), e2.Dir.dot(sn))
    print("angle %3d  sketch-extrude dir.n=%+.3f  binder-extrude dir.n=%+.3f" % (ang, res[ang][0], res[ang][1]))
bad = [a for a, (x, y) in res.items() if abs(x - y) > 1e-6]
if bad: print("REPRODUCED: binder extrude flips direction vs sketch extrude at angles", bad)
else: print("NOT_REPRODUCED: both extrudes agree at all angles")
