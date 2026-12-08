# Issue 34349 (PR 34351): a PartDesign ShapeBinder with TraceSupport, in a body whose placement comes
# from an expression, is left touched after recompute (ShapeBinder::hasPlacementChanged compares
# the placements exactly, and round-off of about 1e-14 counts as a move).
# Check: change the VarSet value that drives the body placement 10 times, recompute, and look at
# the binder's State.
import FreeCAD
doc = FreeCAD.newDocument("t34349")
vs = doc.addObject("App::VarSet", "VarSet")
vs.addProperty("App::PropertyFloat", "Val")
box = doc.addObject("Part::Box", "Box")
box.Placement = FreeCAD.Placement(FreeCAD.Vector(5, -7, 3), FreeCAD.Rotation(30, 20, 10))
body = doc.addObject("PartDesign::Body", "Body")
body.setExpression(".Placement.Rotation.Angle", "VarSet.Val * 3")
body.setExpression(".Placement.Base.x", "VarSet.Val * 2")
doc.recompute()
binder = body.newObject("PartDesign::ShapeBinder", "ShapeBinder")
binder.Support = [(box, "Face6")]
binder.TraceSupport = True
doc.recompute()
touched = 0
for val in range(2, 12):
    vs.Val = val
    doc.recompute()
    if "Touched" in binder.State:
        touched += 1
print("touched after recompute in %d of 10 changes" % touched)
if touched:
    print("REPRODUCED: the traced ShapeBinder stays touched after recompute (%d/10)" % touched)
else:
    print("NOT_REPRODUCED: the binder was never left touched")
