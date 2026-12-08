# Issue 18658: Part::Sweep of two rectangular sections (rotated 45 deg about Z, standing in XZ) along a
# straight spine gives a correct solid for dx=100 but a self-intersecting (criss-crossed) solid for dx=200.
# Same geometry as the issue's script, built with Part.makePolygon instead of Draft.makeRectangle.
# Check: build both sweeps with Part::Sweep (Solid, not Frenet), run Shape.check(True) (BOP check) and
# compare the volume with the expected prism volume (section area x length).
import FreeCAD as App, Part
doc = App.newDocument("r18658")
Z = 2000; L = 1000
def sweep(dx):
    V = App.Vector
    s1 = doc.addObject("Part::Feature", "S1_%d" % dx)
    s1.Shape = Part.makePolygon([V(-dx, dx, 0), V(dx, -dx, 0), V(dx, -dx, Z), V(-dx, dx, Z), V(-dx, dx, 0)])
    s2 = doc.addObject("Part::Feature", "S2_%d" % dx)
    s2.Shape = Part.makePolygon([V(L + dx, dx, 0), V(L - dx, -dx, 0), V(L - dx, -dx, Z), V(L + dx, dx, Z), V(L + dx, dx, 0)])
    sp = doc.addObject("Part::Feature", "Sp_%d" % dx)
    sp.Shape = Part.Wire([Part.makeLine(V(0, 0, 0), V(L, 0, 0))])
    sw = doc.addObject("Part::Sweep", "Sweep_%d" % dx)
    sw.Sections = [s1, s2]; sw.Spine = sp; sw.Solid = True; sw.Frenet = False
    doc.recompute()
    sh = sw.Shape
    try:
        sh.check(True); chk = "ok"
    except Exception as e:
        chk = str(e).replace("\n", " ")[:200]
    print("dx=%d valid=%s solids=%d volume=%.1f expected=%.1f check=%s" % (dx, sh.isValid(), len(sh.Solids), sh.Volume if sh.Solids else 0, 2.0 * dx * Z * L, chk))
    return sh, chk
good, cg = sweep(100)
bad, cb = sweep(200)
if cb != "ok" or not bad.isValid() or abs(abs(bad.Volume) - 2.0 * 200 * Z * L) > 1e-3 * 2.0 * 200 * Z * L:
    print("REPRODUCED: dx=200 sweep fails the BOP check (self-intersection)")
else:
    print("NOT_REPRODUCED: dx=200 sweep passes Shape.check(True)")
