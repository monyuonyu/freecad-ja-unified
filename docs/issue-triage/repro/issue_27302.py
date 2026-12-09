# Issue 27302: after a Pocket (in a body ending with Loft/Pocket features) the whole model disappears without an
# error. Opens the reporter's file, recomputes everything, and checks that the Body's tip shape is non-empty and
# valid and can be triangulated for display (the symptom is visual), and lists every feature whose shape is null, invalid, or has (almost) no volume.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "27302", "BottleKratkyInsertNewWayLoft.FCStd"))
for o in doc.Objects:
    o.touch()
doc.recompute()
bad = []
for body in [o for o in doc.Objects if o.TypeId == "PartDesign::Body"]:
    print(body.Name, "tip", body.Tip.Name if body.Tip else None, flush=True)
    for f in body.Group:
        if not f.isDerivedFrom("PartDesign::Feature"):
            continue
        sh = f.Shape
        vol = sh.Volume if not sh.isNull() else 0.0
        st = [s for s in f.State if s != "Up-to-date"]
        print("  %-20s %-28s null=%s valid=%s solids=%d vol=%.1f %s" % (f.Name, f.TypeId, sh.isNull(),
              (not sh.isNull()) and sh.isValid(), 0 if sh.isNull() else len(sh.Solids), vol, st), flush=True)
    tip = body.Shape
    if tip.isNull() or tip.Volume < 1e-6 or not tip.isValid():
        bad.append("%s tip null=%s" % (body.Name, tip.isNull()))
    else:
        pts, tris = tip.tessellate(0.1)
        print("  tessellation of body: %d points %d triangles" % (len(pts), len(tris)), flush=True)
        if not tris:
            bad.append("%s tip has no triangles" % body.Name)
print("REPRODUCED (%s)" % "; ".join(bad) if bad else "NOT_REPRODUCED (every Body tip is a valid non-empty solid)")
