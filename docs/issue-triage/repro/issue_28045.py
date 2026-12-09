# Issue 28045: dragging the bottom line of the reporter's sketch (two lines joined by two large tangent
# arcs, with an angle/equal/distance set) fails with "ValueError: Failed to move geometries".
# Opens drag_test.FCStd and replays a drag of geometry 3 (the bottom line) the way ViewProviderSketch
# does: moveGeometries([(3, 0)], offset, True) with growing offsets, down and up, and counts failures.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "28045", "drag_test.FCStd"))
sk = doc.getObject("Sketch")
P("solve", sk.solve(), "dof?", len(sk.Geometry), "geos", len(sk.Constraints), "constraints")
fails = []
# the reporter's logged call first
try:
    sk.moveGeometries([(3, 0)], App.Vector(4.27535, -38.4783, 0), True)
    P("reporter's call ok")
except Exception as e:
    fails.append(("reporter", str(e)))
    P("reporter's call failed:", e)
doc2 = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "28045", "drag_test.FCStd"))
sk = doc2.getObject("Sketch")
for i in range(1, 61):
    dy = -1.0 * i
    try:
        sk.moveGeometries([(3, 0)], App.Vector(0.1 * i, dy, 0), True)
    except Exception as e:
        fails.append((dy, str(e)))
for i in range(1, 61):
    try:
        sk.moveGeometries([(3, 0)], App.Vector(0, 1.0 * i, 0), True)
    except Exception as e:
        fails.append((i, str(e)))
P("failures", len(fails), fails[:4])
P(("REPRODUCED %d drag steps failed" % len(fails)) if fails else "NOT_REPRODUCED all drag steps solved")
