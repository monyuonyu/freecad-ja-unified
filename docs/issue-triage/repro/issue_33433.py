# Issue 33433: Fillet at the edge where a cone/cylinder pillar meets a plane gives bad surfaces
# (the conical face is wrongly extended). Recompute the file, check the Fillet result: validity,
# BOP check (of the fillet and of its base, so a fault already in the base is not blamed on the
# fillet), and whether the volume/bounding box changed far more than a small fillet would.
import FreeCAD, os
doc = FreeCAD.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33433", "bad-fillets.FCStd"))
for o in doc.Objects:
    o.touch()
doc.recompute()
f = doc.getObject("Fillet")
b = f.BaseFeature
print("fillet state", f.State, "edges", f.Base[1], "radius", f.Radius)
fs, bs = f.Shape, b.Shape
print("valid", fs.isValid(), "base vol", round(bs.Volume, 3), "fillet vol", round(fs.Volume, 3))
print("base bbox", bs.BoundBox); print("fill bbox", fs.BoundBox)
try:
    fs.check(True); chk = "check ok"
except Exception as e:
    chk = "check: %s" % str(e)[:300]
print(chk)
try:
    bs.check(True); bchk = "base check ok"
except Exception as e:
    bchk = "base check: %s" % str(e)[:200]
print(bchk)
# a fillet may add or remove only a little material: compare to radius^2 * total edge length
L = sum(bs.getElement(e).Length for e in f.Base[1])
limit = (f.Radius.Value ** 2) * L
dv = abs(bs.Volume - fs.Volume)
print("volume change", round(dv, 3), "rough upper bound", round(limit, 3), "faces", len(bs.Faces), "->", len(fs.Faces))
if (not fs.isValid()) or ("ok" not in chk and "ok" in bchk) or dv > limit:
    print("REPRODUCED (fillet result is invalid or changes far more material than the fillet)")
else:
    print("NOT_REPRODUCED (needs a visual check)")
