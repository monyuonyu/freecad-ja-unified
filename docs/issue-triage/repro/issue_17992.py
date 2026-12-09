# Issue 17992: external geometry from Body001.Edge21 in Sketch003 turns from Circle to Ellipse after
# changing Sketch002 constraint (Edge10 distance 8 -> 6), then the external geometry breaks.
import os
import FreeCAD as App, Part
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/17992/Unnamed.fcstd")
doc.recompute()
b = doc.getObject("Draft"); s3 = doc.getObject("Sketch003"); s2 = doc.getObject("Sketch002")
e = b.Shape.Edge21
def desc(c):
    n = c.__class__.__name__
    if n == "Ellipse": return "Ellipse(maj=%.4f min=%.4f)" % (c.MajorRadius, c.MinorRadius)
    if n in ("Circle", "ArcOfCircle"): return n + "(r=%.4f c=%s)" % (c.Radius, tuple(round(x, 3) for x in c.Center))
    if n == "ArcOfEllipse": return "ArcOfEllipse(maj=%.4f min=%.4f)" % (c.MajorRadius, c.MinorRadius)
    return n
print("Body001.Edge21:", desc(e.Curve), "closed", e.isClosed())
s3.addExternal("Draft", "Edge21"); doc.recompute()
ext = [desc(g) for g in s3.ExternalGeo][2:]
print("Sketch003 ext before:", ext, s3.getStatusString())
idx = [i for i, c in enumerate(s2.Constraints) if c.Type == "Distance" and c.First == 9][0]
s2.setDatum(idx, App.Units.Quantity("6 mm")); doc.recompute()
ext2 = [desc(g) for g in s3.ExternalGeo][2:]
print("Body001 Edge count", len(b.Shape.Edges))
print("Sketch003 ext after:", ext2, s3.getStatusString(), "ExternalGeometry:", s3.ExternalGeometry)
broken = len(ext2) < len(ext) or ext2[-1].split("(")[0] != ext[-1].split("(")[0] or s3.getStatusString() != "Valid"
print(("REPRODUCED: " if broken else "NOT_REPRODUCED: ") + "before %s after %s" % (ext, ext2))
