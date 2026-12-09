# Issue 33814: PD Pad on the end face of an additive pipe/loft adds nothing (worked in 1.1.0).
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/data/33814/part-additive-problem.FCStd")
pad = d.getObject("Pad"); base = d.getObject("AdditivePipe")
for o in d.Objects: o.touch()
d.recompute()
add = pad.AddSubShape.Volume
print("base vol %.1f  pad tool vol %.1f  pad result vol %.1f  state %s" % (base.Shape.Volume, add, pad.Shape.Volume, pad.State))
grew0 = pad.Shape.Volume - base.Shape.Volume
pad.FuzzyTolerance = -1; pad.touch(); d.recompute()
print("FuzzyTolerance=-1 -> pad result vol %.1f" % pad.Shape.Volume)
pad.FuzzyTolerance = 0
if grew0 < add * 0.5:
    print("REPRODUCED: the pad adds %.1f of %.1f" % (grew0, add))
else:
    print("NOT_REPRODUCED")
