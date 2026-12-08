# Issue 16292: exporting the object "Cut" of the attached smallpot.FCStd to STEP gives an "empty" file
# (slicers and FreeCAD's own import see no geometry), although Check Geometry finds no error.
# The file uses the Curves addon (Sketch_On_Surface), so it is opened WITHOUT recompute and the stored
# shape of Cut is exported. Check: export with Import.export and with Shape.exportStep, read both back
# with Part.read, and compare faces/solids/volume with the original.
import FreeCAD, Part, Import, os, tempfile
path = os.path.join(os.environ["TRIAGE_DL"], "16292", "smallpot.FCStd")
doc = FreeCAD.openDocument(path)
cut = doc.getObject("Cut")
s = cut.Shape
print("orig: valid=%s solids=%d faces=%d volume=%.3f" % (s.isValid(), len(s.Solids), len(s.Faces), s.Volume))
tmp = tempfile.mkdtemp()
res = {}
p1 = os.path.join(tmp, "imp.step"); Import.export([cut], p1)
p2 = os.path.join(tmp, "shape.step"); s.exportStep(p2)
for k, p in (("Import.export", p1), ("exportStep", p2)):
    b = Part.read(p)
    vol = b.Volume if b.Solids else 0.0
    print("%s: size=%d valid=%s solids=%d faces=%d volume=%.3f" % (k, os.path.getsize(p), b.isValid(), len(b.Solids), len(b.Faces), vol))
    res[k] = (len(b.Faces), vol)
bad = [k for k, (nf, v) in res.items() if nf == 0 or abs(v - s.Volume) > 1e-3 * max(1.0, abs(s.Volume))]
if bad:
    print("REPRODUCED: STEP re-read differs from the original for", bad)
else:
    print("NOT_REPRODUCED: STEP re-read has the same faces/volume")
