# Issue 17313: Part::Scale drops the Base object's placement (result sits at the origin), unlike Draft Clone.
import FreeCAD as App, Part
doc = App.newDocument("t")
box = doc.addObject("Part::Box", "Box")
box.Placement = App.Placement(App.Vector(20, 45, 0), App.Rotation(-26, -18, 9))
res = {}
for uni, f in ((True, 1.0), (True, 2.0), (False, (2.0, 1.0, 1.0))):
    sc = doc.addObject("Part::Scale", "Scale")
    sc.Base = box; sc.Uniform = uni
    if uni: sc.UniformScale = f
    else: sc.XScale, sc.YScale, sc.ZScale = f
    doc.recompute()
    exp = box.Shape.copy()
    m = App.Matrix()
    if uni: m.scale(f, f, f)
    else: m.scale(*f)
    exp = exp.transformGeometry(m)
    d = sc.Shape.BoundBox.Center.distanceToPoint(exp.BoundBox.Center)
    print("uniform=%s factor=%s scale bbox center %s expected %s  dist %.3f  Scale.Placement %s" % (uni, f, sc.Shape.BoundBox.Center, exp.BoundBox.Center, d, sc.Placement))
    res[(uni, str(f))] = d
bad = [k for k, d in res.items() if d > 1e-3]
print(("REPRODUCED: scaled result not where the scaled base is for %s" % bad) if bad else "NOT_REPRODUCED")
