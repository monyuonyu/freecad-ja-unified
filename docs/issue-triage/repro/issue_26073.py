# Issue 26073: Part Design body (helix threads + PolarPattern + Mirrored) fails at the last stages: the
# PolarPattern makes invalid geometry and the Mirrored does not show. Opens the reporter's file, recomputes all
# features and reports each feature's state and shape validity.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "26073", "FinalRenderBug.FCStd"))
for o in doc.Objects:
    o.touch()
doc.recompute()
bad = []
for body in [o for o in doc.Objects if o.TypeId == "PartDesign::Body"]:
    for f in body.Group:
        if not f.isDerivedFrom("PartDesign::Feature"):
            continue
        sh = f.Shape
        ok = (not sh.isNull()) and sh.isValid()
        st = [s for s in f.State if s != "Up-to-date"]
        print("%-22s %-28s valid=%s solids=%d %s" % (f.Name, f.TypeId, ok, 0 if sh.isNull() else len(sh.Solids), st), flush=True)
        if not ok or "Invalid" in f.State:
            bad.append(f.Name)
print("REPRODUCED (failing/invalid: %s)" % ", ".join(bad) if bad else "NOT_REPRODUCED (all features valid)")
