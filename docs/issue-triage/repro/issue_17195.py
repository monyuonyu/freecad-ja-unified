# Issue 17195: SubShapeBinder of App::Plane (Body origin XZ plane) / PartDesign::Plane ends up on the wrong plane
# (placement applied twice) or invisible. Checks shape normal, and in GUI the bounding box of the rendered node.
import FreeCAD as App, Part
_log = open('/tmp/b41_17195.log', 'w')
def print(*a, **k):
    _log.write(' '.join(str(x) for x in a) + '\n'); _log.flush()
doc = App.newDocument("t")
body = doc.addObject("PartDesign::Body", "Body")
xz = [o for o in body.Origin.OriginFeatures if o.Role == "XZ_Plane"][0]
b1 = body.newObject("PartDesign::SubShapeBinder", "B1"); b1.Support = [(xz, ("",))]
dp = body.newObject("PartDesign::Plane", "DP"); dp.MapMode = "Deactivated"
dp.Placement = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(1, 0, 0), 30))
b2 = body.newObject("PartDesign::SubShapeBinder", "B2"); b2.Support = [(dp, ("",))]
doc.recompute()
bad = []
for b, ref, name in ((b1, xz, "App::Plane XZ"), (b2, dp, "PartDesign::Plane rotX30")):
    sh = b.Shape
    exp = ref.Placement.Rotation.multVec(App.Vector(0, 0, 1))
    if sh.isNull() or not sh.Faces:
        print(name, "binder shape empty/null:", sh.isNull(), sh.ShapeType if not sh.isNull() else "")
        # planes may be just edges/no faces
        bad.append(name + " empty"); continue
    f = sh.Faces[0]
    n = f.normalAt(*f.Surface.parameter(f.CenterOfMass)) if False else f.Surface.Axis
    n = sh.Placement.Rotation.multVec(App.Vector(0,0,0)) * 0 + n
    print(name, "shape placement", sh.Placement, "face axis", n, "expected", exp, "binder Placement", b.Placement)
    if abs(abs(n.dot(exp)) - 1) > 1e-6: bad.append(name)
try:
    import FreeCADGui as Gui
    if App.GuiUp:
        from pivy import coin
        for b, name in ((b1, "B1"), (b2, "B2")):
            vo = b.ViewObject
            act = coin.SbViewportRegion()
            bba = coin.SoGetBoundingBoxAction(act); bba.apply(vo.RootNode)
            bb = bba.getBoundingBox()
            sb = b.Shape.BoundBox
            rb = (bb.getMin().getValue(), bb.getMax().getValue())
            ok = all(abs(rb[0][i] - (sb.XMin, sb.YMin, sb.ZMin)[i]) < 1e-3 and abs(rb[1][i] - (sb.XMax, sb.YMax, sb.ZMax)[i]) < 1e-3 for i in range(3))
            if not ok: bad.append(name + " rendered bbox != shape bbox")
            print(name, "Visibility", vo.Visibility, "rendered bbox", bb.getMin().getValue(), bb.getMax().getValue(), "shape bbox", b.Shape.BoundBox)
except Exception as e:
    print("gui check failed", e)
print(("REPRODUCED: wrong orientation for %s" % bad) if bad else "NOT_REPRODUCED: binder shape normals match the plane")

if App.GuiUp:
    import os; os._exit(0)
