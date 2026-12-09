# Issue 32777: PartDesign Draft with a PullDirection (an edge) and Angle 0 gives no geometry; with Angle 0.01 it works.
# Uses the attached file's Draft002 (Angle 0, PullDirection = CopyDraft001 Edge1) and then sets Angle to 0.01.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "32777", "Draft.FCStd"))
doc.recompute()
d = doc.Draft002
def show(tag):
    s = d.Shape
    print(tag, "Angle", d.Angle, "state", d.State, "null", s.isNull(), "valid", (not s.isNull()) and s.isValid(),
          "vol %.2f" % (s.Volume if not s.isNull() else 0), "base vol %.2f" % d.BaseFeature.Shape.Volume, flush=True)
    return (not s.isNull()) and s.isValid() and "Invalid" not in d.State and abs(s.Volume - d.BaseFeature.Shape.Volume) > 1e-6
ok0 = show("angle 0")
d.Angle = 0.01
doc.recompute()
ok1 = show("angle 0.01")
print("REPRODUCED (angle 0 fails, 0.01 works: %s/%s)" % (ok0, ok1) if (not ok0 and ok1) else "NOT_REPRODUCED (angle 0 ok=%s, 0.01 ok=%s)" % (ok0, ok1))
