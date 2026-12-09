# Issue 33755: a Pad "Up to face" to a face of the body fails ("The feature could not be created with the
# given parameters"), while the same Pad up to a datum plane lying on that face works.
# Opens the reporter's file, detaches the datum (in the file it is attached to the Pad itself = cycle),
# then pads up to the datum and up to each face of the base (PolarPattern) that lies in the datum's plane
# (those faces are flat BSplineSurfaces made by the Loft).
import os
import FreeCAD as App

doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "33755", "PadFailure.FCStd"))
pad = doc.getObject("Pad")
dp = doc.getObject("DatumPlane")
base = doc.getObject("PolarPattern")
pl = dp.Placement
dp.MapMode = "Deactivated"
dp.AttachmentSupport = None
dp.Placement = pl
doc.recompute()
n = pl.Rotation.multVec(App.Vector(0, 0, 1))
o = pl.Base
print("datum at", o, "normal", n)
pad.UpToFace = (dp, [""])
doc.recompute()
ok_datum = pad.isValid() and pad.Shape.isValid()
print("up to datum: state", pad.State, "volume", round(pad.Shape.Volume, 3) if pad.Shape.Solids else None)
cands = []
for i, f in enumerate(base.Shape.Faces):
    # the bottom faces come from a Loft: flat, but stored as BSplineSurface
    if all(abs((v.Point - o).dot(n)) < 1e-6 for v in f.Vertexes) and abs((f.CenterOfMass - o).dot(n)) < 1e-6:
        cands.append("Face%d" % (i + 1))
        print(" candidate Face%d" % (i + 1), f.Surface.__class__.__name__, "isPlanar", f.Surface.isPlanar() if hasattr(f.Surface, "isPlanar") else "?")
print("coplanar faces of the base", cands)
fails = []
for c in cands:
    pad.UpToFace = (base, [c])
    doc.recompute()
    good = pad.isValid() and bool(pad.Shape.Solids)
    print(" up to", c, "state", pad.State, "volume", round(pad.Shape.Volume, 3) if good else None)
    if not good:
        fails.append(c)
if cands:
    # what makeElementPrismUntil gets when it "removes the limits": a face on the bare surface
    import Part
    f = base.Shape.getElement(cands[0])
    bare = Part.Face(f.Surface)
    print("face bbox", f.BoundBox, "face on the bare BSpline surface bbox", bare.BoundBox)
    # the same face, but as a Geom_Plane (what the fix would make): pad up to it
    plf = doc.addObject("Part::Feature", "PlanarCopy")
    plf.Shape = Part.Face(Part.Plane(f.CenterOfMass, n), f.Wires[0])
    doc.recompute()
    pad.UpToFace = (plf, ["Face1"])
    doc.recompute()
    print("up to the same face as a Plane: state", pad.State, "volume",
          round(pad.Shape.Volume, 3) if pad.Shape.Solids else None)
if ok_datum and fails:
    print("REPRODUCED up to datum works, up to face fails for", fails)
elif not cands:
    print("NOT_REPRODUCED (no coplanar base face found; check the script)")
else:
    print("NOT_REPRODUCED datum ok=%s, all %d faces work" % (ok_datum, len(cands)))
