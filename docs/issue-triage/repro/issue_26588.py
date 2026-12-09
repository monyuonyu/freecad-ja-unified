# Issue 26588: PolarPattern of subtractive helixes gives a defective ring (faults at 12 and 3 o'clock).
import os
import FreeCAD as App, Part, sys
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/26588/GearRingRendering/V3RingPolar.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
bad = []
for o in doc.Objects:
    if o.TypeId.startswith("PartDesign::") and o.TypeId != "PartDesign::Body":
        sh = o.Shape
        v = sh.isValid() if not sh.isNull() else None
        print(o.Name, o.TypeId, o.State, "valid", v, "solids", len(sh.Solids) if not sh.isNull() else 0); sys.stdout.flush()
        if "Invalid" in o.State or v is False: bad.append(o.Name)
tip = [b for b in doc.Objects if b.TypeId == "PartDesign::Body"][0].Tip
print("tip", tip.Name, "check:", end=" ")
try:
    tip.Shape.check(True); print("ok")
except Exception as e:
    print("problems:", str(e)[:300]); bad.append("check:" + tip.Name)
pp = [o for o in doc.Objects if o.TypeId == "PartDesign::PolarPattern"]
for p in pp:
    print(p.Name, "Refine", p.Refine, "occurrences", p.Occurrences, "originals", [x.Name for x in p.Originals])
    p.Refine = not p.Refine; doc.recompute()
    print("  with Refine=%s: valid %s state %s" % (p.Refine, p.Shape.isValid(), p.State)); sys.stdout.flush()
    p.Refine = not p.Refine; doc.recompute()
print("REPRODUCED: " + ", ".join(bad) if bad else "NOT_REPRODUCED: all features valid")
