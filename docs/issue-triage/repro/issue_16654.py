# Issue 16654: Part Fillet fails on the refined shape but works on the same edges of the unrefined shape
import os
import FreeCAD as App, glob
f = glob.glob(os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/16654/**/*.FCStd", recursive=True)[0]
d = App.openDocument(f); d.recompute()
f1, f2 = d.getObject("Fillet001"), d.getObject("Fillet002")
for fo in (f1, f2):
    base = fo.Base.Shape
    print(fo.Label, "on", fo.Base.Label, "state", fo.State, "edges", [e[0] for e in fo.Edges],
          "base valid", base.isValid(), flush=True)
    for e in fo.Edges:
        ed = base.Edges[e[0] - 1]
        fs = base.ancestorsOfType(ed, __import__("Part").Face)
        print("   Edge%d %s len %.3f faces %s" % (e[0], type(ed.Curve).__name__, ed.Length, [type(x.Surface).__name__ for x in fs]), flush=True)
print("file objects: Fillet001 invalid =", "Invalid" in f1.State, " Fillet002 invalid =", "Invalid" in f2.State, "(Fillet001 edge numbers no longer match, see fair test below)")
# Fair test: take the edges Fillet002 uses on the unrefined shape, find the matching edges on the refined shape
import Part
ru, rr = f2.Base.Shape, f1.Base.Shape
rad = f2.Edges[0][1]
sel = []
for e in f2.Edges:
    eu = ru.Edges[e[0] - 1]
    mid = eu.valueAt((eu.FirstParameter + eu.LastParameter) / 2)
    m = [i for i, er in enumerate(rr.Edges) if er.distToShape(Part.Vertex(mid))[0] < 1e-6]
    print("unrefined Edge%d -> refined" % e[0], [i + 1 for i in m], flush=True)
    sel += [i for i in m if i not in sel]
out = {}
for name, shp, edges in (("unrefined", ru, [ru.Edges[e[0] - 1] for e in f2.Edges]), ("refined", rr, [rr.Edges[i] for i in sel])):
    try:
        r = shp.makeFillet(rad, edges); out[name] = r.isValid(); print("direct makeFillet on", name, ": ok valid", r.isValid(), "vol %.3f" % r.Volume, flush=True)
    except Exception as ex:
        out[name] = False; print("direct makeFillet on", name, ": FAILED", ex, flush=True)

if out.get("unrefined") and not out.get("refined"):
    print("REPRODUCED: same (matching) edges fillet fine on the unrefined shape but fail on the refined one")
else:
    print("NOT_REPRODUCED", out)
