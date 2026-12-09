# Issue 27561: PartDesign polar pattern of a subtractive helix ("spiral cut") is displayed wrongly.
# Opens the issue's file, recomputes, and checks the PolarPattern result: validity (BOPCheck), solid
# count, volume against Pad - N x (single cut volume), and whether tessellation at the default
# deviation produces triangles for every face (a face without triangles shows as a hole).
# Note: the expected volume assumes the rotated cuts do not overlap each other and remove equal volumes.
import os, FreeCAD, Part
path = os.path.join(os.environ["TRIAGE_DL"], "27561", "wyciecie-po-spirali.FCStd")
doc = FreeCAD.openDocument(path)
doc.recompute()
pad = doc.getObject("Pad").Shape
hel = doc.getObject("SubtractiveHelix").Shape
pp = doc.getObject("PolarPattern")
print("states", [(o.Name, o.State) for o in doc.Objects if o.State])
print("pattern occurrences", getattr(pp, "Occurrences", None), "mode", getattr(pp, "Mode", None))
s = pp.Shape
cut1 = pad.Volume - hel.Volume
n = pp.Occurrences if isinstance(getattr(pp, "Occurrences", None), int) else 0
print("pad vol", round(pad.Volume, 3), "helix result vol", round(hel.Volume, 3), "one cut", round(cut1, 3))
print("pattern vol", round(s.Volume, 3), "expected about", round(pad.Volume - n * cut1, 3), "solids", len(s.Solids), "valid", s.isValid())
err = ""
try:
    s.check(True)
except Exception as e:
    err = str(e).replace("\n", " | ")[:300]
print("check", repr(err))
empty = []
s2 = s.copy()
s2.tessellate(0.1)
for i, f in enumerate(s2.Faces):
    v, t = f.tessellate(0.1)
    if not t:
        empty.append(i + 1)
print("faces", len(s2.Faces), "faces without triangles", empty)
# GeomAbs_C0 reports also come from the single helix sweep, so they are printed but not counted
herr = ""
try:
    hel.check(True)
except Exception as e:
    herr = str(e).count("GeomAbs_C0")
print("helix result C0 reports", herr, "pattern C0 reports", err.count("GeomAbs_C0"))
missing = (pad.Volume - s.Volume) / cut1 if cut1 else 0
print("cuts present by volume", round(missing, 3), "of", n)
bad = (not s.isValid()) or empty or (n and abs(s.Volume - (pad.Volume - n * cut1)) > 1e-3 * pad.Volume)
print("REPRODUCED: pattern result is broken" if bad else "NOT_REPRODUCED: pattern result is valid and meshes completely")
