# Issue 34662: PartDesign LinearPattern of an AdditivePipe fails with "Null shape"
# (TopoShapeExpansion.cpp) when the pipe has Refine = True, and works with Refine = False.
# Check: open the reporter's file, pattern the AdditivePipe 20 mm along the sketch H axis and
# along Y_Axis (both ways) with Refine True and False, and look at the pattern's state and shape.
import os, FreeCAD as App
src = os.path.join(os.environ["TRIAGE_DL"], "34662", "LinearPattern_fails_when_refine_true.FCStd")
doc = App.openDocument(src)
body = doc.getObject("Body"); pipe = doc.getObject("AdditivePipe")
sk = doc.getObject("Sketch")
yaxis = next(f for f in body.Origin.OriginFeatures if f.Role == "Y_Axis")
xaxis = next(f for f in body.Origin.OriginFeatures if f.Role == "X_Axis")
res = {}
for refine in (True, False):
    for name, dirn in (("X_Axis", (xaxis, [""])), ("Y_Axis", (yaxis, [""]))):
        for rev in (False, True):
            pipe.Refine = refine
            lp = body.newObject("PartDesign::LinearPattern", "LP")
            lp.Originals = [pipe]
            lp.Direction = dirn
            lp.Length = 20.0
            lp.Reversed = rev
            lp.Occurrences = 2
            body.Tip = lp
            doc.recompute()
            ok = lp.isValid() and not lp.Shape.isNull() and lp.Shape.isValid()
            vol = lp.Shape.Volume if not lp.Shape.isNull() else 0
            key = (refine, name, "reversed" if rev else "forward")
            res[key] = ok
            print(key, "state", lp.State, repr(lp.getStatusString()), "valid", ok, "vol %.1f" % vol, "pipe vol %.1f" % pipe.Shape.Volume)
            body.Tip = pipe
            doc.removeObject(lp.Name)
            doc.recompute()
bad_true = [k for k, v in res.items() if k[0] and not v]
bad_false = [k for k, v in res.items() if not k[0] and not v]
if bad_true and not bad_false:
    print("REPRODUCED (fails only with Refine=True: %s)" % bad_true)
elif bad_true or bad_false:
    print("REPRODUCED? (fails also with Refine=False: true=%s false=%s)" % (bad_true, bad_false))
else:
    print("NOT_REPRODUCED")
