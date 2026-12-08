# Issue 16320: the knurled part (object Cut001 of the attached knurl.FCStd) exports fine to STL but the
# STEP file shows holes in slicers and when re-imported into FreeCAD. The file uses the Curves addon
# (Sketch_On_Surface), so it is opened WITHOUT recompute and the stored shape is exported.
# Check: export Cut001 with Import.export, read it back with Part.read, compare validity, face count,
# shell closure and volume with the original.
import FreeCAD, Part, Import, os, tempfile
path = os.path.join(os.environ["TRIAGE_DL"], "16320", "knurl.FCStd")
doc = FreeCAD.openDocument(path)
o = doc.getObject("Cut001")
s = o.Shape
def desc(x):
    shells = x.Shells
    closed = all(sh.isClosed() for sh in shells) if shells else False
    vol = x.Volume if x.Solids else 0.0
    return "valid=%s solids=%d faces=%d shells_closed=%s volume=%.3f" % (x.isValid(), len(x.Solids), len(x.Faces), closed, vol), closed, vol
d0, c0, v0 = desc(s)
print("orig:", d0)
p = os.path.join(tempfile.mkdtemp(), "k.step"); Import.export([o], p)
b = Part.read(p)
d1, c1, v1 = desc(b)
print("reread:", d1)
try:
    b.check(True)
    print("reread check(True): ok")
except Exception as e:
    print("reread check(True):", str(e)[:300])
if len(b.Faces) != len(s.Faces) or c0 != c1 or abs(v1 - v0) > 1e-3 * max(1.0, abs(v0)) or not b.isValid():
    print("REPRODUCED: STEP re-read differs from the original")
else:
    print("NOT_REPRODUCED: STEP re-read matches the original (faces, closure, volume, validity)")
