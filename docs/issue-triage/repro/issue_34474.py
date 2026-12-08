# Issue 34474 (PR 34497): when a PartDesign Fillet/Chamfer result fails BRepAlgo::IsValid, FeatureFillet/FeatureChamfer
# run ShapeFix_ShapeTolerance::LimitTolerance in place on the result, which shares edges/vertices with the base feature,
# so the base feature's tolerances change (and earlier features can turn invalid).
# Checks: tolerances of the base feature's edges/vertices before and after adding a fillet (and a chamfer) on a blade root edge.
import FreeCAD as App, Part

def bezier(points):
    c = Part.BezierCurve()
    c.setPoles([App.Vector(x, y, 0) for x, y in points])
    return c.toShape()

def make(doc):
    a, b, c, d = (8.5, 1.25), (50.9, 19.4), (53.1, 18.1), (8.5, -1.25)
    profile = Part.Wire([
        bezier([a, (25.6, 1.0), (41.3, 3.7), b]),
        Part.makeLine(App.Vector(*b, 0), App.Vector(*c, 0)),
        bezier([c, (42.9, 1.6), (26.6, -1.5), d]),
        Part.makeLine(App.Vector(*d, 0), App.Vector(*a, 0)),
    ])
    blade = Part.Face(profile).extrude(App.Vector(0, 0, 16))
    hub = Part.makeCylinder(9, 22, App.Vector(0, 0, -7))
    shape = doc.addObject("Part::Feature", "Shape")
    shape.Shape = hub.fuse(blade).Solids[0]
    body = doc.addObject("PartDesign::Body", "Body")
    body.BaseFeature = shape
    doc.recompute()
    base = body.Group[0]
    root = App.BoundBox(8.4, 1.2, 14.9, 8.6, 1.3, 16.1)
    for i, e in enumerate(base.Shape.Edges):
        if root.isInside(e.BoundBox):
            return body, base, "Edge%d" % (i + 1)
    return body, base, None

def tols(s):
    return [x.Tolerance for x in s.Edges + s.Vertexes]

changed = []
for kind, prop, val in (("Fillet", "Radius", 0.5), ("Chamfer", "Size", 0.5)):
    doc = App.newDocument("t" + kind)
    body, base, edge = make(doc)
    if edge is None:
        print("SKIP %s: blade root edge not found" % kind); continue
    before = tols(base.Shape)
    f = body.newObject("PartDesign::" + kind, kind)
    f.Base = (base, [edge]); setattr(f, prop, val)
    doc.recompute()
    after = tols(base.Shape)
    diff = sum(1 for p, q in zip(before, after) if p != q)
    print("%s: feature valid=%s, base sub-shapes with changed tolerance=%d/%d, base shape valid=%s, min tol before=%g after=%g"
          % (kind, f.isValid(), diff, len(before), base.Shape.isValid(), min(before), min(after)))
    if diff:
        changed.append(kind)
if changed:
    print("REPRODUCED: base feature tolerances changed by", changed)
else:
    print("NOT_REPRODUCED: base feature tolerances unchanged")
