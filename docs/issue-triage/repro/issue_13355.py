# Issue 13355: PartDesign Pad -> PolarPattern -> Groove gives a gear with broken spots (Cura reports model
# errors). Open the reporter's file, recompute, and check the Groove result: shape validity (isValid/check),
# BOP check, and whether its mesh is closed and manifold.
import os, traceback
import FreeCAD as App
import Part, MeshPart
res = []
try:
    d = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "13355", "Anomaly.FCStd"))
    d.recompute()
    for name in ("Pad", "PolarPattern", "Groove"):
        o = d.getObject(name)
        s = o.Shape
        print(name, o.State, "valid", s.isValid(), "solids", len(s.Solids), "faces", len(s.Faces), "volume %.4f" % s.Volume)
    for name in ("PolarPattern", "Groove"):
        try:
            d.getObject(name).Shape.check(True)
            print(name, "check(runBopCheck=True): no problem")
        except Exception as e:
            print(name, "check(runBopCheck=True):", str(e)[:600])
            if name == "Groove":
                res.append("Groove fails the BOP check")
    ctl = MeshPart.meshFromShape(Shape=d.getObject("PolarPattern").Shape, LinearDeflection=0.05, AngularDeflection=0.2, Relative=False)
    print("control: PolarPattern mesh solid", ctl.isSolid())
    s = d.getObject("Groove").Shape
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.2, Relative=False)
    print("mesh points", m.CountPoints, "facets", m.CountFacets, "solid", m.isSolid(), "nonmanifold", m.hasNonManifolds(),
          "selfintersect", m.hasSelfIntersections(), "open edges", len(m.getNonUniformOrientedFacets()))
    if not m.isSolid():
        res.append("mesh of the Groove is not closed")
    if m.hasNonManifolds():
        res.append("mesh of the Groove has non-manifold edges")
    # does the Groove's FuzzyTolerance property avoid it? (information only)
    g = d.getObject("Groove")
    print("Groove FuzzyTolerance default", g.FuzzyTolerance)
    for tol in (1e-5, 1e-4, 1e-3, 1e-2):
        g.FuzzyTolerance = tol; d.recompute()
        try:
            g.Shape.check(True); ok = True
        except Exception:
            ok = False
        mm = MeshPart.meshFromShape(Shape=g.Shape, LinearDeflection=0.05, AngularDeflection=0.2, Relative=False)
        print("FuzzyTolerance", tol, "BOP check ok", ok, "mesh solid", mm.isSolid(), "volume %.4f" % g.Shape.Volume)
except Exception:
    traceback.print_exc()
    res.append("exception")
print(("REPRODUCED: " + "; ".join(res)) if res else "NOT_REPRODUCED: Groove after PolarPattern is valid and meshes to a closed manifold solid")
