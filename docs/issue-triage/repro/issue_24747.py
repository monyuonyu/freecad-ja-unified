# Issue 24747: PartDesign Fillet (large radius ~7.6 mm) on a plate with 24 hex pockets leaves one pocket with a broken
# face (missing section when slicing). Opens the reporter's file, recomputes and checks the Fillet result: state,
# isValid, Part check (BOP check), and whether the 24 pockets' filleted faces are alike (face areas grouped by pocket
# are compared through a histogram of face areas).
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "24747", "bottleHolderBuggyFillet.FCStd"))
doc.recompute()
f = doc.getObject("Fillet")
sh = f.Shape
print("fillet state", f.State, "radius", f.Radius, "edges", len(f.Base[1]) if f.Base else 0, flush=True)
print("valid", sh.isValid(), "solids", len(sh.Solids), "faces", len(sh.Faces), "vol %.1f" % sh.Volume, flush=True)
err = ""
try:
    sh.check(True)
except Exception as e:
    err = str(e)[:400]
print("check:", err or "ok", flush=True)
from collections import Counter
c = Counter(round(x.Area, 1) for x in sh.Faces)
odd = sorted((a, n) for a, n in c.items() if n % 4 != 0 and a > 1.0)
print("face areas not in multiples of 4 (symmetric pockets):", odd[:20], flush=True)
bad = ("Invalid" in f.State) or (not sh.isValid()) or bool(err)
print("REPRODUCED (fillet result broken: valid=%s check=%s)" % (sh.isValid(), err[:120] or "ok") if bad else "NOT_REPRODUCED (Fillet result is valid and passes the check)")
