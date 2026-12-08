# Issue 18756: rectangle with a filleted corner, dragging the rectangle gives
# "gp_Circ::SetRadius() - radius should be positive" / "Invalid solution from DogLeg solver".
import FreeCAD as App, Part, Sketcher
doc = App.newDocument()
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
V = App.Vector
pts = [V(0, 0, 0), V(40, 0, 0), V(40, 20, 0), V(0, 20, 0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]))
for i in range(4):
    sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1))
sk.addConstraint(Sketcher.Constraint("Horizontal", 0)); sk.addConstraint(Sketcher.Constraint("Horizontal", 2))
sk.addConstraint(Sketcher.Constraint("Vertical", 1)); sk.addConstraint(Sketcher.Constraint("Vertical", 3))
doc.recompute()
# fillet the corner point without keeping the corner lines (the default of the fillet tool);
# the console then shows the "radius should be positive" / "Invalid solution from DogLeg solver" lines
sk.fillet(0, 2, 5.0, True, False)
doc.recompute()
arcs = [i for i, g in enumerate(sk.Geometry) if "Arc" in type(g).__name__]
print("after fillet: geometries", len(sk.Geometry), "arcs", arcs, "radius", [sk.Geometry[i].Radius for i in arcs])
bad = []
lines = [i for i, g in enumerate(sk.Geometry) if "LineSegment" in type(g).__name__]
print("lines", [(i, sk.Geometry[i].StartPoint, sk.Geometry[i].EndPoint) for i in lines])
# drag the whole rectangle by one of its lines in small steps, as a mouse drag in edit mode does
# (moveGeometry with relative=False moves the picked point of the edge; pos 0 = the edge itself)
import random
random.seed(1)
cur = sk.Geometry[lines[-1]].StartPoint
for step in range(1, 121):
    tgt = cur + V(random.uniform(-6, 6), random.uniform(-6, 6), 0)
    try:
        sk.moveGeometry(lines[-1], 0, tgt, False)
    except Exception as e:
        bad.append("step %d raised %s" % (step, e)); break
    radii = [sk.Geometry[i].Radius for i in arcs]
    if any(not (x > 1e-9) for x in radii):
        bad.append("step %d: radius %s" % (step, radii)); break
    cur = tgt
print("final radii", [sk.Geometry[i].Radius for i in arcs], "solve", sk.solve())
if bad:
    print("REPRODUCED:", bad[:3])
else:
    print("NOT_REPRODUCED: dragging keeps a positive fillet radius and the solver succeeds")
