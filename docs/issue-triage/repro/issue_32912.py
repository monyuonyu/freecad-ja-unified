# Issue 32912: PartDesign Pocket "Through all" (Pocket001, "slope up to wall") leaves the corner of the wall uncut.
# Measures how much of the base solid is left inside the prism of the pocket's sketch after the pocket.
import FreeCAD as App, Part, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "32912", "router.FCStd"))
doc.recompute()
pk = doc.Pocket001
sk = pk.Profile[0]
print("Pocket001 state", pk.State, "valid", pk.Shape.isValid(), "solids", len(pk.Shape.Solids), flush=True)
face = Part.Face(Part.Wire(sk.Shape.Edges)) if not sk.Shape.Faces else sk.Shape.Faces[0]
try:
    faces = Part.makeFace(sk.Shape.Wires, "Part::FaceMakerBullseye")
except Exception as e:
    faces = face
n = sk.Placement.Rotation.multVec(App.Vector(0, 0, 1))
L = 2000
base = pk.BaseFeature.Shape
res = pk.Shape
lefts = []
print("sketch normal", n, "Reversed", pk.Reversed, "Type", pk.Type, "sketch bbox", sk.Shape.BoundBox)
for sgn, tag in ((-1, "-normal"), (1, "+normal")):
    prism = faces.extrude(n * L * sgn)
    b = base.common(prism).Volume
    r = res.common(prism).Volume
    lf = res.common(prism)
    print("prism %s: base material inside %.3f, left after pocket %.3f, left solids %d, bbox %s" % (tag, b, r, len(lf.Solids), lf.BoundBox if r > 0 else "-"), flush=True)
    lefts.append(r)
left = max(lefts)
print("REPRODUCED (%.3f mm^3 of material left inside the through-all pocket)" % left if left > 1e-3 else "NOT_REPRODUCED (nothing left inside the pocket prism)")
