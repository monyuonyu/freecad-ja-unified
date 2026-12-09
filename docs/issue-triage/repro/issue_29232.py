# Issue 29232: a slot (two arcs + two lines, tangent at the ends, as the Slot tool makes it) drawn
# horizontally; deleting its Horizontal constraint and adding Vertical on the top line leaves the slot
# horizontal, and dragging an arc centre then fails ("Invalid solution from DogLeg", "Failed to move").
# Builds the slot with the same geometry/constraints as DrawSketchHandlerSlot, swaps the constraint,
# solves and checks whether the line became vertical, then drags an arc centre.
import FreeCAD as App, Part, Sketcher, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
V = App.Vector
doc = App.newDocument("slot")
sk = doc.addObject("Sketcher::SketchObject", "Sketch")
r = 10.0
a1 = Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), r), 1.5707963, 4.712389)   # left arc
a2 = Part.ArcOfCircle(Part.Circle(V(60, 0, 0), V(0, 0, 1), r), -1.5707963, 1.5707963)  # right arc
l1 = Part.LineSegment(V(0, r, 0), V(60, r, 0))    # top
l2 = Part.LineSegment(V(0, -r, 0), V(60, -r, 0))  # bottom
sk.addGeometry([a1, a2, l1, l2], False)
C = Sketcher.Constraint
sk.addConstraint([
    C("Tangent", 0, 1, 2, 1), C("Tangent", 0, 2, 3, 1),
    C("Tangent", 1, 1, 3, 2), C("Tangent", 1, 2, 2, 2),
    C("Equal", 0, 1), C("Horizontal", 2)])
doc.recompute()
P("initial solve", sk.solve())
# replace Horizontal (last) by Vertical on the top line
sk.delConstraint(len(sk.Constraints) - 1)
sk.addConstraint(C("Vertical", 2))
rc = sk.solve()
doc.recompute()
g = sk.Geometry[2]
dx = abs(g.EndPoint.x - g.StartPoint.x); dy = abs(g.EndPoint.y - g.StartPoint.y)
P("after swap solve rc", rc, "top line dx %.4f dy %.4f" % (dx, dy), "radii", round(sk.Geometry[0].Radius, 4), round(sk.Geometry[1].Radius, 4))
vertical = dx < 1e-6 and dy > 1e-3
drag_fail = 0
for i in range(1, 21):
    try:
        sk.moveGeometries([(1, 3)], V(60 + i, -2.0 * i, 0))
    except Exception as e:
        drag_fail += 1
P("drag failures", drag_fail)
if vertical and drag_fail == 0:
    P("NOT_REPRODUCED slot turned vertical and drags solve")
else:
    P("REPRODUCED vertical=%s drag failures=%d" % (vertical, drag_fail))
