# Issue 25173: Sketch002 (on DatumPlane001, FlatFace on ReferenceCut.Face9) jumps when the
# spreadsheet angle schaaf_helling is stepped by 1 degree. Step 43..47 and watch the plane's
# normal and in-plane X axis.
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/25173/x_nieuwe-schaaf.6FCStd/nieuwe-schaaf 6FCStd.FCStd")
sh = [o for o in d.Objects if o.TypeId == "Spreadsheet::Sheet"][0]
cell = sh.getCellFromAlias("schaaf_helling")
prev = None; jumps = []
for v in (43, 44, 45, 46, 47):
    sh.set(cell, str(v)); d.recompute()
    r = d.Sketch002.Placement.Rotation
    n = r.multVec(App.Vector(0, 0, 1)); x = r.multVec(App.Vector(1, 0, 0))
    print("angle %d: normal=(%.3f,%.3f,%.3f) xaxis=(%.3f,%.3f,%.3f) pos=%s" % ((v,) + tuple(n) + tuple(x) + (d.Sketch002.Placement.Base,)))
    if prev:
        dn = n.getAngle(prev[0]) * 57.3; dx = x.getAngle(prev[1]) * 57.3
        if dn > 10 or dx > 10: jumps.append((v - 1, v, round(dn, 1), round(dx, 1)))
    prev = (n, x)
if jumps:
    print("REPRODUCED: sketch orientation jumps (from, to, normal change deg, x-axis change deg):", jumps)
else:
    print("NOT_REPRODUCED: smooth change")
