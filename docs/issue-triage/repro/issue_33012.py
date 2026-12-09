# Issue 33012: PartDesign Thickness on the bottom face fails on bodies with a protruding spherical dome
# ("BRep_API: command not done"). The reporter later found the plain case works on recent builds and that
# Join=Intersection or outward still fail. Tries Arc/Intersection x inward/outward on the bottom face of each body.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33012", "box-sphere.FCStd"))
doc.recompute()
fails = []
for body in [o for o in doc.Objects if o.TypeId == "PartDesign::Body"]:
    tip = body.Tip
    sh = tip.Shape
    faces = [(f.BoundBox.ZMin + f.BoundBox.ZMax, i) for i, f in enumerate(sh.Faces) if f.Surface.__class__.__name__ == "Plane" and abs(f.BoundBox.ZLength) < 1e-6]
    bottom = "Face%d" % (min(faces)[1] + 1)
    res = []
    for join in ("Arc", "Intersection"):
        for rev in (False, True):
            th = doc.addObject("PartDesign::Thickness", "Th")
            body.addObject(th)
            th.Base = (tip, [bottom]); th.Value = 1.0; th.Join = join; th.Reversed = rev
            doc.recompute()
            good = "Invalid" not in th.State and th.Shape.isValid() and th.Shape.Volume < sh.Volume - 1e-6
            res.append("%s/%s:%s" % (join, "outward" if rev else "inward", "ok" if good else "FAIL"))
            if not good:
                fails.append("%s %s %s" % (body.Label, join, "outward" if rev else "inward"))
            body.removeObject(th); doc.removeObject(th.Name)
            body.Tip = tip
    print(body.Label, "tip", tip.Name, "bottom", bottom, "vol %.1f" % sh.Volume, res, flush=True)
print("REPRODUCED (Thickness fails: %s)" % "; ".join(fails) if fails else "NOT_REPRODUCED (all Thickness variants work)")
