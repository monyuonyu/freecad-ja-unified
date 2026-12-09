# Issue 29954: PD Mirrored fails ("One transformed shape does not intersect the support") once a subtractive cylinder is added.
import os
import FreeCAD as App
f = os.environ.get("TRIAGE_PILOT", ".") + "/data/29954/adapter_AC2.FCStd.zip"
for allow in (False, True):
    d = App.openDocument(f)
    d.getObject("Body").AllowCompound = allow
    for o in d.Objects: o.touch()
    d.recompute()
    print("AllowCompound=%s" % allow)
    for n in ("AdditivePipe002", "Pad", "Cylinder", "Mirrored"):
        o = d.getObject(n); s = o.Shape
        print("  %-16s %-26s solids=%d vol=%.0f" % (n, o.State, len(s.Solids), s.Volume))
    m = d.getObject("Mirrored"); c = d.getObject("Cylinder")
    res = ("Mirrored", "Invalid" in m.State, m.Shape.Volume < c.Shape.Volume * 1.2)
    print("  mirrored broken:", res[1] or res[2])
    App.closeDocument(d.Name)
print("NOT_REPRODUCED as reported: without AllowCompound the recompute stops earlier at AdditivePipe002 "
      "('Result has multiple solids'); with AllowCompound the Mirrored succeeds.")
