# Issue 17157: TechDraw iso view of a Group of two touching bodies shows lines that should be hidden;
# with a fused source the view is right. Compare visible edges.
import os
import FreeCAD as App, glob, Part, TechDraw
f = glob.glob(os.environ.get("TRIAGE_PILOT", ".") + "/b4_0/files/17157/**/*.FCStd", recursive=True)[0]
d = App.openDocument(f)
d.recompute()
page = d.getObject("Page")
grp = d.getObject("Group")
bodies = [o for o in grp.Group if o.TypeId == "PartDesign::Body"]
fu = d.addObject("Part::MultiFuse", "Fused"); fu.Shapes = bodies; fu.Refine = False
d.recompute()
direc = App.Vector(1, -1, 1)
def mk(name, src):
    v = d.addObject("TechDraw::DrawViewPart", name); page.addView(v)
    v.Source = [src]; v.Direction = direc; v.XDirection = App.Vector(1, 1, 0); v.ScaleType = "Custom"; v.Scale = 1
    return v
vg = mk("VG", grp); vf = mk("VF", fu)
d.recompute()
def summary(v):
    es = v.getVisibleEdges()
    return len(es), round(sum(e.Length for e in es), 3)
g = summary(vg); fs = summary(vf)
print("group source: visible edges %d total length %s" % g, flush=True)
print("fused source: visible edges %d total length %s" % fs, flush=True)
# a fuse adds intersection edges where solids meet, so compare lengths: group should not be longer
if g[1] > fs[1] + 1e-3:
    print("REPRODUCED: group view draws %.3f mm more visible line than the fused view" % (g[1] - fs[1]))
else:
    print("NOT_REPRODUCED")
for b in bodies: print(b.Label, b.Shape.BoundBox, b.Shape.Volume)
print("common volume", bodies[0].Shape.common(bodies[1].Shape).Volume)
# which group-view edges are not in fused view (by midpoint)
def mids(v): return [e.valueAt((e.FirstParameter+e.LastParameter)/2) for e in v.getVisibleEdges()]
mf = mids(vf)
for e in vg.getVisibleEdges():
    m = e.valueAt((e.FirstParameter+e.LastParameter)/2)
    if min((m - x).Length for x in mf) > 0.01: print("extra edge len %.2f mid %s" % (e.Length, m))
