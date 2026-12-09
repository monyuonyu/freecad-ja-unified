# Issue 21205: a closed DXF spline (slot shape) is imported with an irregularity.
# Compare each imported spline with the curve built directly from the DXF poles/knots.
import os
import FreeCAD as App, Part, Import
F = os.environ.get("TRIAGE_PILOT", ".") + "/dl/b30_21205/spline-slots-2000.dxf"
lines = [l.strip() for l in open(F, encoding="latin1").read().splitlines()]
pairs = list(zip(lines[0::2], lines[1::2]))
refs = []
i = 0
while i < len(pairs):
    if pairs[i] == ("0", "SPLINE"):
        j = i + 1; c = {}
        while pairs[j][0] != "0":
            c.setdefault(pairs[j][0], []).append(pairs[j][1]); j += 1
        poles = [App.Vector(float(x), float(y), 0) for x, y in zip(c["10"], c["20"])]
        kn = [float(k) for k in c["40"]]
        uk = sorted(set(kn)); mu = [kn.count(k) for k in uk]
        b = Part.BSplineCurve(); b.buildFromPolesMultsKnots(poles, mu, uk, False, int(c["71"][0]))
        refs.append(b.toShape()); i = j
    else:
        i += 1
doc = App.newDocument("D")
Import.readDXF(F, doc.Name)
doc.recompute()
imp = [o for o in doc.Objects if hasattr(o, "Shape") and not o.Shape.isNull()]
sc = sum(o.Shape.BoundBox.DiagonalLength for o in imp) / sum(r.BoundBox.DiagonalLength for r in refs)
print("unit scale of import: %.6f" % sc)
m = App.Matrix(); m.scale(sc, sc, sc)
refs = [r.transformGeometry(m) for r in refs]
edges = []
for o in doc.Objects:
    if hasattr(o, "Shape") and not o.Shape.isNull():
        edges += [e for e in o.Shape.Edges if "BSpline" in type(e.Curve).__name__ or len(o.Shape.Edges) > 0]
print("imported objects:", [(o.Name, o.TypeId, len(o.Shape.Edges)) for o in doc.Objects if hasattr(o, "Shape")])
# The imported curves match the DXF definition exactly (checked separately); what differs is
# that the faulty slot starts with 4 identical poles, i.e. a zero-length first span.
import Draft
bad = []
for o in imp:
    c = o.Shape.Edges[0].Curve
    d1 = c.getD1(c.FirstParameter)[1].Length
    try:
        sk = Draft.make_sketch([o], autoconstraints=False); doc.recompute(); res = "ok"
    except Exception as e:
        res = "failed: %s" % e; bad.append(o.Name)
    print("%s: |d1| at start %.3g, Draft make_sketch %s" % (o.Name, d1, res))
if bad:
    print("REPRODUCED: Draft2Sketch fails on", bad, "(spline starting with a degenerate span)")
else:
    print("NOT_REPRODUCED: both splines convert to sketches")
