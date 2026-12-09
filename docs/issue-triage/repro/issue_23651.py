# Issue 23651: a SubShapeBinder in one Body that references a datum plane of another Body
# gets no shape (nothing is created, no error). Checks whether the binder's Shape is a planar face
# after recompute, for a PartDesign::Plane and for the Body's origin XY plane.
import FreeCAD, Part
doc = FreeCAD.newDocument("b")
b1 = doc.addObject("PartDesign::Body", "Body")
b2 = doc.addObject("PartDesign::Body", "Body001")
pl = b1.newObject("PartDesign::Plane", "DatumPlane")
pl.MapMode = "Deactivated"
pl.Placement = FreeCAD.Placement(FreeCAD.Vector(0, 0, 5), FreeCAD.Rotation())
doc.recompute()
print("plane type", pl.TypeId, "shape null", pl.Shape.isNull(), [s.ShapeType for s in [pl.Shape]] if not pl.Shape.isNull() else "")
res = {}
for name, sup in (("datum", [(pl, ("",))]), ("datum_in_body", [(b1, (pl.Name + ".",))]),
                  ("originXY", [(b1, (b1.Origin.Name + "." + b1.Origin.OriginFeatures[3].Name + ".",))])):
    sb = b2.newObject("PartDesign::SubShapeBinder", "Binder_" + name)
    try:
        sb.Support = sup
        doc.recompute()
        sh = sb.Shape
        ok = (not sh.isNull()) and len(sh.Faces) >= 1
        print(name, "state", sb.State, "null", sh.isNull(), "faces", 0 if sh.isNull() else len(sh.Faces),
              "type", "" if sh.isNull() else sh.ShapeType)
    except Exception as e:
        ok = False
        print(name, "error", e)
    res[name] = ok
if not all(res.values()):
    print("REPRODUCED", res)
else:
    print("NOT_REPRODUCED", res)
