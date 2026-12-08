# Issue 21972: Placement.Rotation.Axis.x/.y/.z and .Angle driven by separate expressions;
# switching the driving value gives a wrong rotation until a second recompute.
import FreeCAD as App
d = App.newDocument("t")
vs = d.addObject("App::VarSet", "VarSet")
vs.addProperty("App::PropertyBool", "rotation", "Base")
b = d.addObject("PartDesign::Body", "Body")
b.setExpression(".Placement.Rotation.Angle", "VarSet.rotation == 0 ? 90 deg : 180 deg")
b.setExpression(".Placement.Rotation.Axis.x", "VarSet.rotation == 0 ? 0 : 0.71")
b.setExpression(".Placement.Rotation.Axis.y", "VarSet.rotation == 0 ? 0 : 0.71")
b.setExpression(".Placement.Rotation.Axis.z", "VarSet.rotation == 0 ? 1 : 0")
def expect(flag):
    return App.Rotation(App.Vector(0.71, 0.71, 0), 180) if flag else App.Rotation(App.Vector(0, 0, 1), 90)
bad = []
for flag in (False, True, False, True, False):
    vs.rotation = flag; d.recompute()
    got = b.Placement.Rotation
    ok = got.isSame(expect(flag), 1e-4)
    b.touch(); d.recompute(); again = b.Placement.Rotation
    print("rotation=%s  after 1 recompute: axis=%s angle=%.2f ok=%s | after 2nd: axis=%s ok=%s" % (
        flag, got.Axis, got.Angle * 57.29578, ok, again.Axis, again.isSame(expect(flag), 1e-4)))
    if not ok: bad.append(flag)
if bad: print("REPRODUCED: wrong rotation after one recompute for rotation =", bad)
else: print("NOT_REPRODUCED: rotation correct after one recompute every time")
