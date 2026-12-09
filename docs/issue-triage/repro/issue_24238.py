# Issue 24238: Trim of the circle near external lines removes the whole circle.
# Check: does trim delete the circle, and do the external lines actually reach the circle?
import os
import FreeCAD as App, math
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/24238/doc.FCStd")
s = doc.Sketch129
circ = s.Geometry[0]
R = circ.Radius
for gid in (-4, -7):
    e = s.getGeometry(gid) if hasattr(s, "getGeometry") else None
for i, eg in enumerate(s.ExternalGeo):
    if "Line" in str(type(eg)) or "Line" in str(eg):
        d = max(math.hypot(p.x, p.y) for p in (eg.StartPoint, eg.EndPoint))
        print("ext", -i-1, "farthest end from centre: %.4f (R=%.4f) gap=%.4f" % (d, R, R - d))
n0 = len(s.Geometry)
s.trim(0, App.Vector(R, 0, 0))
doc.recompute()
n1 = len(s.Geometry)
circles = [g for g in s.Geometry if "Circle" in str(g)]
print("geometry before/after:", n0, n1, "circle-like left:", circles)
if not circles:
    print("REPRODUCED: trim removed the whole circle (but see gap above: external lines do not touch the circle)")
else:
    print("NOT_REPRODUCED: circle was split")
