# Issue 13081: TechDraw "Add Centerline Between 2 Points" ignores Orientation Vertical/Horizontal (always Aligned).
# Makes a 2-point centerline between two diagonal vertices of a box's top view with each mode and checks
# whether the centerline edge is vertical for VERTICAL(0) and horizontal for HORIZONTAL(1).
import FreeCAD as App, TechDraw

def edges(v):
    out = []
    for k in range(0, 500):
        try:
            out.append(v.getEdgeByIndex(k))
        except Exception:
            break
    return out

d = App.newDocument("T")
box = d.addObject("Part::Box", "Box"); box.Length = 40; box.Width = 20; box.Height = 10
page = d.addObject("TechDraw::DrawPage", "Page")
tpl = d.addObject("TechDraw::DrawSVGTemplate", "Template"); page.Template = tpl
v = d.addObject("TechDraw::DrawViewPart", "View"); page.addView(v); v.Source = [box]; v.Direction = App.Vector(0, 0, 1)
d.recompute()
verts = []
for i in range(0, 50):
    try:
        verts.append(("Vertex%d" % i, v.getVertexByIndex(i).Point))
    except Exception:
        break
a = verts[0]
b = next(x for x in verts[1:] if abs(x[1].x - a[1].x) > 1e-3 and abs(x[1].y - a[1].y) > 1e-3)
print("using", a[0], a[1], b[0], b[1], flush=True)
n0 = len(edges(v))
res = {}
for mode, name in ((0, "VERTICAL"), (1, "HORIZONTAL"), (2, "ALIGNED")):
    tag = v.makeCenterLine([a[0], b[0]], mode)
    d.recompute()
    es = edges(v)
    e = es[-1]
    p0, p1 = e.Vertexes[0].Point, e.Vertexes[-1].Point
    dx, dy = abs(p1.x - p0.x), abs(p1.y - p0.y)
    res[name] = (round(dx, 3), round(dy, 3))
    print(name, "edges", n0, "->", len(es), "CL dx,dy", res[name], "Mode", v.getCenterLine(tag).Mode, flush=True)
    v.removeCenterLine(tag); d.recompute()
vert_ok = res["VERTICAL"][0] < 1e-3
hor_ok = res["HORIZONTAL"][1] < 1e-3
if not vert_ok or not hor_ok:
    print("REPRODUCED: 2-point centerline ignores orientation: VERTICAL", res["VERTICAL"], "HORIZONTAL", res["HORIZONTAL"], "ALIGNED", res["ALIGNED"])
else:
    print("NOT_REPRODUCED: VERTICAL and HORIZONTAL centerlines are axis-aligned")
