# Issue 17708: Part.Face built from the 2D offset (makeOffset2D) of a closed B-spline wire is invalid,
# though both wires are closed and valid. Check a periodic B-spline and a B-spline closed by a line
# (the shape of the report), print isValid of the offset face.
import Part, math
from FreeCAD import Base
def bwire(closed):
    if closed:
        pts = [Base.Vector(10 * math.cos(2 * math.pi * i / 12), 6 * math.sin(2 * math.pi * i / 12), 0) for i in range(12)]
    else:
        pts = [Base.Vector(4 + 10 * math.sin(math.pi * i / 20), -8 * math.cos(math.pi * i / 20), 0) for i in range(21)]
    c = Part.BSplineCurve(); c.interpolate(pts, PeriodicFlag=closed)
    w = Part.Wire(c.toShape())
    if not closed:
        v = w.OrderedVertexes
        w = Part.Wire([w, Part.makePolygon([v[-1].Point, v[0].Point])])
    return w
bad = []
for closed, inter in ((True, False), (False, True)):
    w = bwire(closed)
    off = w.makeOffset2D(0.5, 0, fill=False, intersection=inter)
    f = Part.Face(off)
    print("periodic" if closed else "bspline+line", "wire valid", w.isValid(), "offset closed", off.isClosed(),
          "offset curves", sorted({type(e.Curve).__name__ for e in off.Edges}), "face valid", f.isValid())
    if not f.isValid():
        bad.append("periodic" if closed else "bspline+line")
print("REPRODUCED (invalid face from offset: %s)" % ", ".join(bad) if bad else "NOT_REPRODUCED")
