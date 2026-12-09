# Issue 24599: Core DatumPlane attached "Tangent to surface" (vertex + XY plane) comes out
# rotated 180 deg about the plane normal compared to the plane it is attached to.
import os
import FreeCAD as App
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/files01/24599/Example001.FCStd")
doc.recompute()
for o in doc.Objects:
    if hasattr(o, "MapMode") and o.MapMode != "Deactivated":
        print(o.Name, o.TypeId, o.MapMode, [(s[0].Name, s[1]) for s in o.AttachmentSupport])
dp = [o for o in doc.Objects if hasattr(o, "MapMode") and o.MapMode == "TangentPlane"]
rot180 = False
for d in dp:
    ref = []
    for obj, subs in d.AttachmentSupport:
        for sub in subs:
            so = obj.getSubObject(sub, retType=1) if sub else obj
            if so is not None and so.TypeId == "App::Plane": ref.append(so)
    if not ref: continue
    R = ref[0].getGlobalPlacement().Rotation; D = d.getGlobalPlacement().Rotation
    xr, xd = R.multVec(App.Vector(1,0,0)), D.multVec(App.Vector(1,0,0))
    nr, nd = R.multVec(App.Vector(0,0,1)), D.multVec(App.Vector(0,0,1))
    print(d.Name, "normal dot %.3f  x-axis dot %.3f" % (nr.dot(nd), xr.dot(xd)))
    if nr.dot(nd) > 0.999 and xr.dot(xd) < -0.999: rot180 = True
print("REPRODUCED: datum plane x-axis is opposite to the plane's (180 deg about normal)" if rot180
      else "NOT_REPRODUCED: datum plane aligned with its plane")
