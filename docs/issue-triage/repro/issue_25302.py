# Issue 25302: Part Loft between two SubShapeBinders of annular faces (tube ends) should
# give a tapered pipe. Force a recompute of everything and inspect the Loft result.
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/25302/mwe.FCStd")
for o in d.Objects: o.touch()
d.recompute()
for b in (d.Binder, d.Binder001):
    print(b.Name, "faces", len(b.Shape.Faces), "wires", len(b.Shape.Wires))
L = d.Loft
print("Loft valid:", L.isValid(), "status:", L.getStatusString())
s = L.Shape
if not L.isValid() or s.isNull():
    print("REPRODUCED: Loft fails (%s)" % L.getStatusString())
else:
    print("Loft shape:", s.ShapeType, "faces", len(s.Faces), "volume %.4g" % s.Volume)
    if len(s.Faces) < 4 or abs(s.Volume) < 1e-6:
        print("REPRODUCED: Loft is not a pipe taper")
    else:
        print("NOT_REPRODUCED: Loft gives a pipe")
