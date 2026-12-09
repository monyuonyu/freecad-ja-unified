# Issue 18058: Refine produces shapes whose BOP check reports "invalid curve on surface".
import os
import FreeCAD as App, Part
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/18058/refine.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
res = {}
for o in doc.Objects:
    if o.TypeId.startswith("PartDesign::") and hasattr(o, "Refine") and not o.Shape.isNull():
        errs = []
        try: o.Shape.check(True)
        except Exception as e: errs = [l for l in str(e).splitlines() if l.strip()]
        res[o.Name] = errs
        print(o.Name, o.TypeId, "Refine=", o.Refine, "valid=", o.Shape.isValid(), "checkerrs=", len(errs), sorted(set(errs))[:4])
# compare with refine off
bad_on = {k for k, v in res.items() if v}
for o in doc.Objects:
    if hasattr(o, "Refine"): o.Refine = False
doc.recompute()
bad_off = set()
for k in res:
    o = doc.getObject(k)
    try: o.Shape.check(True)
    except Exception as e: bad_off.add(k); print("refine off still bad:", k, str(e).splitlines()[:2])
print("bad with refine:", sorted(bad_on), " bad without:", sorted(bad_off))
if bad_on - bad_off: print("REPRODUCED: check errors only with Refine on:", sorted(bad_on - bad_off))
else: print("NOT_REPRODUCED")
