# Issue 32486: PartDesign Fillet works on one helical edge of a SubtractiveHelix thread but fails
# ("BRep_API: command not done") on the other one.
# Opens the reporter's TestScrew.FCStd, recomputes, then tries a 1 mm fillet (as the existing
# Fillet on Edge3) on every long non-straight, non-circular edge of the SubtractiveHelix.
import os, shutil, tempfile
import FreeCAD as App, Part

src = os.path.join(os.environ["TRIAGE_DL"], "32486", "TestScrew.FCStd")
tmp = tempfile.mkdtemp(); path = os.path.join(tmp, "t32486.FCStd"); shutil.copy(src, path)
doc = App.openDocument(path)
doc.recompute()
helix = doc.getObject("SubtractiveHelix"); fil = doc.getObject("Fillet")
print("OCC", Part.OCC_VERSION, "existing Fillet", fil.Base, fil.State, "valid", fil.Shape.isValid())
sh = helix.Shape
cands = []
for i, e in enumerate(sh.Edges, 1):
    t = e.Curve.TypeId
    if "Line" in t or "Circle" in t: continue
    if e.Length < 20: continue
    cands.append(("Edge%d" % i, t, round(e.Length, 2)))
print("helical candidates", cands)
fails, oks = [], []
for name, t, L in cands:
    try:
        r = sh.makeFillet(1.0, [sh.getElement(name)])
        ok = r.isValid() and r.Volume > 0
        (oks if ok else fails).append(name)
        print(" ", name, t, L, "-> ok" if ok else "-> invalid result")
    except Exception as ex:
        fails.append(name); print(" ", name, t, L, "-> fails:", ex)
if fails and oks:
    print("REPRODUCED fillet works on", oks, "but fails on", fails)
elif fails:
    print("REPRODUCED? fillet fails on all helical edges", fails)
else:
    print("NOT_REPRODUCED fillet works on all helical edges", oks)
shutil.rmtree(tmp, ignore_errors=True)
