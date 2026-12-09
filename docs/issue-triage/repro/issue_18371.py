# Issue 18371: in egg.FCStd a Hole (subtractive) adds material / a Pad removes material. The base model is
# built from a BSpline sweep and is reported as defective. Checks volume change sign of each feature and validity.
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/18371/egg.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
wrong = []
for o in doc.Objects:
    if o.TypeId.startswith("PartDesign::") and hasattr(o, "BaseFeature") and o.BaseFeature and not o.Shape.isNull():
        dv = o.Shape.Volume - o.BaseFeature.Shape.Volume
        sub = o.isDerivedFrom("PartDesign::FeatureAddSub") and o.getAddSubType() == "Subtractive" if hasattr(o, "getAddSubType") else None
        kind = getattr(o, "AddSubType", None)
        bad = ""
        try: o.BaseFeature.Shape.check(True)
        except Exception as e: bad = "base invalid(%d)" % len(str(e).splitlines())
        print(o.Name, o.TypeId, kind, o.getStatusString(), "dV %.3f" % dv, "valid", o.Shape.isValid(), bad)
        if kind == "Subtractive" and dv > 1e-6: wrong.append(o.Name)
        if kind == "Additive" and dv < -1e-6: wrong.append(o.Name)
print(("REPRODUCED: features with the wrong volume sign: %s" % wrong) if wrong else "NOT_REPRODUCED")
