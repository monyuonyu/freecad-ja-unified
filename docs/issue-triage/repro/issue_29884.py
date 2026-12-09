# Issue 29884: a PartDesign::LinearPattern made from the console (FreeCADCmd) does not show
# the copies until the Direction is changed in the GUI. The reporter's script calls
# doc.purgeTouched() right before doc.recompute() (copied from the GUI's log). This checks
# the reporter's sequence, and the same sequence without purgeTouched(), on the body's ZLength.
import FreeCAD as App

def run(purge):
    doc = App.newDocument("lp%d" % purge)
    body = doc.addObject("PartDesign::Body", "Body")
    box = body.newObject("PartDesign::AdditiveBox", "Box")
    box.Length = box.Width = box.Height = 2
    doc.recompute()
    zaxis = [o for o in body.Origin.OutList if o.Role == "Z_Axis"][0]
    lp = body.newObject("PartDesign::LinearPattern", "LinearPattern")
    lp.Originals = [box]
    lp.TransformMode = "Whole shape"
    lp.Direction = (zaxis, [""])
    lp.Mode = 0
    lp.Length = 10
    lp.Occurrences = 3
    if purge:
        doc.purgeTouched()
    doc.recompute()
    doc.recompute()
    z = body.Shape.BoundBox.ZLength
    print("purgeTouched=%s: LinearPattern valid=%s touched=%s, body ZLength=%.3f" % (bool(purge), lp.isValid(), "Touched" in lp.State, z))
    return z

with_purge = run(1)
without = run(0)
if abs(without - 12) < 1e-6 and abs(with_purge - 12) > 1e-6:
    print("NOT_REPRODUCED: without purgeTouched() the pattern is computed from the console (ZLength 12); only the reporter's purgeTouched() before recompute() leaves it uncomputed")
elif abs(without - 12) > 1e-6:
    print("REPRODUCED: the pattern is not computed from the console even without purgeTouched() (ZLength %.3f)" % without)
else:
    print("NOT_REPRODUCED: the pattern is computed in both cases")
