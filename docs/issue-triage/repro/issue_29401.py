# Issue 29401: Part union (MultiFuse) of a tubular shaft and an additive helix thread gives an invalid shape.
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/29401/x/freecad-1.1-thread-union-tubular-defect.FCStd")
for o in d.Objects: o.touch()
d.recompute()
bad = []
for o in d.Objects:
    if o.TypeId in ("Part::MultiFuse", "Part::Cut"):
        s = o.Shape
        ok = s.isValid()
        print("%-10s %-15s valid=%s solids=%d err=%s" % (o.Name, o.Label, ok, len(s.Solids), o.State), flush=True)
        if not ok and o.Label.startswith("failed"):
            bad.append(o.Label)
        if not ok:
            # what does the checker say?
            try:
                s.check(True)
            except Exception as e:
                print("   check:", str(e).splitlines()[:3], flush=True)
print("REPRODUCED: invalid fused shapes " + ", ".join(bad) if bad else "NOT_REPRODUCED: all fusions valid", flush=True)
# Diagnosis: the fuse itself is fine; MultiFuse's own refine step (BRepBuilderAPI_RefineModel in
# FeaturePartFuse.cpp, without the closed-check/fixSolidOrientation guard of makeElementRefine) breaks it.
f = d.getObject("Fusion002")
f.Refine = False; f.touch(); d.recompute()
s = f.Shape.copy()
print("Refine=False : valid=%s faces=%d vol=%.1f" % (s.isValid(), len(s.Faces), s.Volume), flush=True)
r = s.removeSplitter()
print("removeSplitter (makeElementRefine): valid=%s faces=%d vol=%.1f" % (r.isValid(), len(r.Faces), r.Volume), flush=True)
f.Refine = True; f.touch(); d.recompute()
print("Refine=True  : valid=%s faces=%d vol=%.1f" % (f.Shape.isValid(), len(f.Shape.Faces), f.Shape.Volume), flush=True)
