# Issue 22381: Symmetric constraint of two rectangle corners about a vertical line
# (rectangle with H/V constraints, line with Vertical) makes the solver fail / report redundancy.
import FreeCAD as App, Part, Sketcher
V = App.Vector
def build(line_x, line_inside=True):
    d = App.newDocument("t")
    s = d.addObject("Sketcher::SketchObject", "Sketch")
    p = [V(0,0,0), V(40,0,0), V(40,20,0), V(0,20,0)]
    for i in range(4): s.addGeometry(Part.LineSegment(p[i], p[(i+1) % 4]))
    for i in range(4): s.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i+1) % 4, 1))
    s.addConstraint(Sketcher.Constraint("Horizontal", 0)); s.addConstraint(Sketcher.Constraint("Horizontal", 2))
    s.addConstraint(Sketcher.Constraint("Vertical", 1)); s.addConstraint(Sketcher.Constraint("Vertical", 3))
    l = s.addGeometry(Part.LineSegment(V(line_x, -5, 0), V(line_x, 30, 0)), True)
    s.addConstraint(Sketcher.Constraint("Vertical", l))
    r0 = s.solve()
    # symmetric: top-left corner (geo 2 end / geo 3 start) and top-right corner about line l
    s.addConstraint(Sketcher.Constraint("Symmetric", 3, 1, 2, 1, l))
    r = s.solve(); d.recompute()
    g = s.Geometry
    mid = (g[2].StartPoint.x + g[2].EndPoint.x) / 2
    out = dict(solve=r, malformed=list(s.MalformedConstraints), redundant=list(getattr(s, "RedundantConstraints", [])),
               conflicting=list(getattr(s, "ConflictingConstraints", [])), mid=round(mid, 4), linex=round(g[l].StartPoint.x, 4),
               status=s.getStatusString())
    App.closeDocument(d.Name)
    return out
bad = []
for lx in (25.0, 15.0, 60.0):
    o = build(lx)
    print("line x=%g:" % lx, o)
    ok = o["solve"] == 0 and abs(o["mid"] - o["linex"]) < 1e-6 and not o["redundant"] and not o["conflicting"]
    if not ok: bad.append(lx)
if bad: print("REPRODUCED: symmetric constraint not satisfied / redundancy reported for line x in", bad)
else: print("NOT_REPRODUCED: rectangle centres on the line without redundancy")
