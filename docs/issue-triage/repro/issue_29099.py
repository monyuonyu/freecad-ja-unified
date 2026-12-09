# Issue 29099: small circular Pocket holes through an AdditiveLoft come out missing or malformed.
# Opens the reporter's HeadFrameProblemDemo2.FCStd, recomputes everything, and checks the Pocket:
# shape valid, the cylindrical hole faces it has (each circle should cut both walls), and whether
# the removed volume matches loft.common(pocket tool) computed separately.
import FreeCAD as App, os, sys
def P(*a):
    print(*a, file=sys.__stdout__, flush=True)
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "29099", "HeadFrameProblemDemo2.FCStd"))
for o in doc.Objects:
    o.touch()
doc.recompute()
loft, pocket, sk = doc.getObject("AdditiveLoft"), doc.getObject("Pocket008"), doc.getObject("Sketch028")
P("pocket state", pocket.State, "valid", pocket.Shape.isValid() if not pocket.Shape.isNull() else "null")
circles = [g for i, g in enumerate(sk.Geometry) if g.TypeId == "Part::GeomCircle" and not sk.getConstruction(i)]
small_r = sorted(set(round(c.Radius, 4) for c in circles))
P("circles in sketch", len(circles), "radii", small_r)
holes = [f for f in pocket.Shape.Faces if f.Surface.TypeId == "Part::GeomCylinder" and round(f.Surface.Radius, 4) in small_r]
P("cylindrical hole faces in result", len(holes))
removed = loft.Shape.Volume - pocket.Shape.Volume
expect = loft.Shape.common(pocket.AddSubShape).Volume
P("removed volume %.4f expected %.4f" % (removed, expect))
bad = (not pocket.Shape.isValid()) or abs(removed - expect) > 1e-3 * max(1.0, expect) or len(holes) < 2 * len(circles)
P("REPRODUCED holes missing/malformed" if bad else "NOT_REPRODUCED every circle cuts both walls")
