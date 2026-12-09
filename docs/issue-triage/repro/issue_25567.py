# Issue 25567: STEP export of a PartDesign Body writes the second-to-last feature instead of the Tip.
import FreeCAD as App, Part, Import, tempfile, os
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b21_25567/doc.FCStd")
body = d.getObject("Body")
def report(tag):
    tip = body.Tip
    feats = [f for f in body.Group if f.isDerivedFrom("PartDesign::Feature")]
    prev = feats[feats.index(tip) - 1]
    f = os.path.join(tempfile.mkdtemp(), "b.step")
    Import.export([body], f)
    s = Part.read(f)
    print("[%s] Tip %s vol %.3f | %s vol %.3f | Body vol %.3f | exported vol %.3f" % (
        tag, tip.Name, tip.Shape.Volume, prev.Name, prev.Shape.Volume, body.Shape.Volume, s.Volume))
    return abs(s.Volume - tip.Shape.Volume) > 1e-3 * tip.Shape.Volume, abs(body.Shape.Volume - tip.Shape.Volume) > 1e-3 * tip.Shape.Volume
bad1, bodybad1 = report("as loaded")
for o in d.Objects: o.touch()
d.recompute()
bad2, bodybad2 = report("after full recompute")
if bad1 or bad2:
    print("REPRODUCED: exported STEP differs from the Tip shape (as loaded=%s, recomputed=%s; Body.Shape itself differs: %s/%s)" % (bad1, bad2, bodybad1, bodybad2))
else:
    print("NOT_REPRODUCED: exported STEP volume equals the Tip shape")
