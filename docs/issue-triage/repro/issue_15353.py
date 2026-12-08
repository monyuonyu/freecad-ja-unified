# Issue 15353: PartDesign Hole with several circles fails with "Removing splitter failed" when threaded
# (ModelThread) / with multiple holes (regression from 0.21.2). Reporter's screen_bracket.FCStd: Hole
# (Sketch003, threaded + modeled thread, Refine) and Hole001 (Sketch004, threaded, Refine).
# Check: recompute everything with all circles real (not construction); then both holes with ModelThread on and off, Refine on and off;
# every case must be valid, without error, and remove material.
import FreeCAD as App, os, sys
FILE = os.path.join(os.environ.get("TRIAGE_DL", ""), "15353", "screen_bracket.FCStd")
doc = App.openDocument(FILE)
for o in doc.Objects: o.touch()
doc.recompute()
# the attached file has 3 of the 4 circles of each sketch as construction (the reporter's workaround):
# make every circle real again so that each hole has several circles, as in the report
for sk in ("Sketch003", "Sketch004"):
    s = doc.getObject(sk)
    for i, g in enumerate(s.Geometry):
        if g.TypeId == "Part::GeomCircle" and s.getConstruction(i):
            s.setConstruction(i, False)
doc.recompute()
body = doc.getObject("Body")
bad = []
for model in (True, False):
    for refine in (True, False):
        for h in ("Hole", "Hole001"):
            o = doc.getObject(h); o.ModelThread = model; o.Refine = refine
        doc.recompute()
        for h in ("Hole", "Hole001"):
            o = doc.getObject(h); base = o.BaseFeature
            err = [x for x in o.State if x in ("Invalid", "Error")]
            dv = base.Shape.Volume - o.Shape.Volume if not o.Shape.isNull() else -1
            n = len(o.Profile[0].Shape.Edges)
            print("ModelThread=%s Refine=%s %s circles=%d state=%s valid=%s removed=%.2f" % (
                model, refine, h, n, err, (not o.Shape.isNull()) and o.Shape.isValid(), dv))
            if err or o.Shape.isNull() or not o.Shape.isValid() or dv <= 0:
                bad.append((h, model, refine))
print(("REPRODUCED: failing holes %s" % bad) if bad else "NOT_REPRODUCED: every hole (modeled thread on/off, refine on/off) is valid and cuts")
