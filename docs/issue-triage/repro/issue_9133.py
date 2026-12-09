# Issue 9133: Part refine (removeSplitter / Refine of fusions) does not merge coplanar-in-surface faces
# when the surface is a Sphere, a Cone, or a SurfaceOfExtrusion of an ellipse.
# Opens the issue's file (two halves of a sphere, cone, extruded ellipse fused) and counts faces of
# each fusion before and after removeSplitter(); also builds the sphere and cone cases from scratch.
import os, FreeCAD, Part
def faces_by_type(s):
    d = {}
    for f in s.Faces:
        n = type(f.Surface).__name__
        d[n] = d.get(n, 0) + 1
    return d
bad = []
# from scratch: two half spheres, two half cones, two half ellipse extrusions
sph = Part.makeSphere(10, FreeCAD.Vector(), FreeCAD.Vector(0, 0, 1), -90, 90, 180)
sph2 = sph.copy(); sph2.rotate(FreeCAD.Vector(), FreeCAD.Vector(0, 0, 1), 180)
cone = Part.makeCone(10, 5, 10, FreeCAD.Vector(), FreeCAD.Vector(0, 0, 1), 180)
cone2 = cone.copy(); cone2.rotate(FreeCAD.Vector(), FreeCAD.Vector(0, 0, 1), 180)
cyl = Part.makeCylinder(10, 10, FreeCAD.Vector(), FreeCAD.Vector(0, 0, 1), 180)
cyl2 = cyl.copy(); cyl2.rotate(FreeCAD.Vector(), FreeCAD.Vector(0, 0, 1), 180)
el = Part.Ellipse(FreeCAD.Vector(), 10, 5)
half1 = Part.Face(Part.Wire([Part.ArcOfEllipse(el, 0, 3.141592653589793).toShape(),
                             Part.LineSegment(FreeCAD.Vector(-10, 0, 0), FreeCAD.Vector(10, 0, 0)).toShape()]))
e1 = half1.extrude(FreeCAD.Vector(0, 0, 10))
e2 = e1.copy(); e2.rotate(FreeCAD.Vector(), FreeCAD.Vector(0, 0, 1), 180)
for name, a, b, want in (("cylinder(control)", cyl, cyl2, 3), ("sphere", sph, sph2, 1),
                         ("cone", cone, cone2, 3), ("ellipse-extrusion", e1, e2, 3)):
    r = a.fuse(b).removeSplitter()
    print(name, "faces after refine", len(r.Faces), faces_by_type(r), "expected", want)
    if len(r.Faces) != want:
        bad.append(name)
p = os.path.join(os.environ.get("TRIAGE_DL", ""), "9133", "refine9133.FCStd")
if os.path.exists(p):
    doc = FreeCAD.openDocument(p)
    doc.recompute()
    for o in doc.Objects:
        if o.TypeId in ("Part::MultiFuse",) or o.Name == "Connect":
            s = o.Shape
            print("file", o.Name, "Refine" , getattr(o, "Refine", None), "faces", len(s.Faces),
                  "after removeSplitter", len(s.removeSplitter().Faces), faces_by_type(s.removeSplitter()))
if [b for b in bad if b != "cylinder(control)"]:
    print("REPRODUCED refine leaves split faces for:", ", ".join(bad))
else:
    print("NOT_REPRODUCED refine merges sphere/cone/ellipse-extrusion faces" + (" (control failed)" if bad else ""))
