# Issue 18436: Pad "UpToFace" onto a cylindrical face stops at the first frontier, so the prism does not
# fill the whole way to the curved face (gap / partial contact). Checks, for each UpToFace pad, whether the
# whole prism bottom lies on the target face (distance of the prism's lowest face vertices to the face).
import os
import FreeCAD as App, Part
doc = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b4_1/dl/18436/PadToCylindrical.FCStd")
for o in doc.Objects: o.touch()
doc.recompute()
bad = []
for o in doc.Objects:
    if o.TypeId == "PartDesign::Pad" and o.Type == "UpToFace":
        tgt = o.UpToFace[0].Shape.getElement(o.UpToFace[1][0]) if not o.UpToFace[0].Shape.isNull() else None
        add = o.AddSubShape
        # sample points of the prism's side edges far end: vertices with min distance along -Z
        far = [v for v in add.Vertexes]
        dists = [Part.Vertex(v.Point).distToShape(tgt)[0] for v in far] if tgt else []
        zmin = min(v.Point.z for v in far)
        lowv = [d for v, d in zip(far, dists) if v.Point.z < zmin + 1e-6]
        common = o.BaseFeature.Shape.common(add).Volume
        print(o.Name, "target", o.UpToFace[0].Name, o.UpToFace[1], tgt.Surface.__class__.__name__ if tgt else None,
              "solids", len(o.Shape.Solids), "overlap with base %.3f" % common,
              "max dist of prism vertices to target %.3f" % max(dists))
        if len(o.Shape.Solids) > 1: bad.append(o.Name)
        if tgt and tgt.Surface.__class__.__name__ == "Cylinder":
            cyl = tgt.Surface
            big = Part.makeCylinder(cyl.Radius, 400, cyl.Center - cyl.Axis * 200, cyl.Axis)
            # ideal prism: the profile pushed far down, minus the inside of the target cylinder; keep the
            # piece that contains the sketch (top) side
            prof = o.Profile[0].Shape
            face = Part.Face(Part.Wire(prof.Edges)) if len(prof.Wires) == 1 else Part.makeFace(prof.Wires, "Part::FaceMakerBullseye")
            d = o.Profile[0].Placement.Rotation.multVec(App.Vector(0, 0, -1)) if o.Reversed is False else o.Profile[0].Placement.Rotation.multVec(App.Vector(0, 0, 1))
            if add.BoundBox.ZMin > prof.BoundBox.ZMin - 1e-6 and d.z > 0: d = -d
            longp = face.extrude(d * 200)
            pieces = longp.cut(big).Solids
            top = [p for p in pieces if p.distToShape(Part.Vertex(prof.Vertexes[0].Point))[0] < 1e-4]
            ideal = top[0].Volume if top else float("nan")
            print("    actual prism vol %.2f  ideal (up to the cylinder) %.2f" % (add.Volume, ideal))
            if top and abs(add.Volume - ideal) > 0.01 * ideal: bad.append(o.Name)
print(("REPRODUCED: UpToFace pads (cylindrical target) shorter than the prism up to the cylinder: %s" % bad) if bad else "NOT_REPRODUCED: every UpToFace pad reaches the cylinder")
