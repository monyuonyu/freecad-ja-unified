# Issue 33974 (PR 34030): PartDesign Thickness fails ("Failed to make thick solid") when the base
# has a sphere face that carries a location: a subtractive sphere copied by a LinearPattern, or a
# sphere followed by a placed feature. Check: the two cases from the PR's tests, Thickness on the
# bottom face must be valid with one solid.
import FreeCAD, Part
doc = FreeCAD.newDocument("t33974")

def box_with_sphere(center):
    body = doc.addObject("PartDesign::Body", "Body")
    box = doc.addObject("PartDesign::AdditiveBox", "Box")
    box.Length, box.Width, box.Height = 20.0, 10.0, 5.0
    box.Placement = FreeCAD.Placement(FreeCAD.Vector(-10, -5, -5), FreeCAD.Rotation())
    body.addObject(box)
    sph = doc.addObject("PartDesign::SubtractiveSphere", "Sphere")
    sph.Radius = 3.0
    sph.Placement = FreeCAD.Placement(center, FreeCAD.Rotation())
    body.addObject(sph)
    doc.recompute()
    return body, sph

def thickness_on_bottom(body, base, z):
    idx = max((i for i, f in enumerate(base.Shape.Faces, 1)
               if isinstance(f.Surface, Part.Plane) and abs(f.CenterOfMass.z - z) < 1e-7),
              key=lambda i: base.Shape.Faces[i - 1].Area)
    t = doc.addObject("PartDesign::Thickness", "Thickness")
    t.Base = (base, ["Face%d" % idx])
    t.Value = 0.5
    t.Reversed = True
    body.addObject(t)
    doc.recompute()
    return t

bad = []
body, sph = box_with_sphere(FreeCAD.Vector(-6, 0, 0))
pat = doc.addObject("PartDesign::LinearPattern", "LinearPattern")
pat.Originals = [sph]
pat.Direction = (body.Origin.OriginFeatures[0], [""])
pat.Length = 12.0
pat.Occurrences = 2
body.addObject(pat)
doc.recompute()
t1 = thickness_on_bottom(body, pat, -5.0)
ok1 = t1.isValid() and t1.Shape.isValid() and len(t1.Shape.Solids) == 1
print("pattern case: valid", t1.isValid(), "status", t1.getStatusString())
if not ok1: bad.append("pattern")

body2, sph2 = box_with_sphere(FreeCAD.Vector())
lb = doc.addObject("PartDesign::AdditiveBox", "LowerBox")
lb.Length, lb.Width, lb.Height = 20.0, 10.0, 3.0
lb.Placement = FreeCAD.Placement(FreeCAD.Vector(-10, -5, -8), FreeCAD.Rotation())
body2.addObject(lb)
doc.recompute()
t2 = thickness_on_bottom(body2, lb, -8.0)
ok2 = t2.isValid() and t2.Shape.isValid() and len(t2.Shape.Solids) == 1
print("placed-feature case: valid", t2.isValid(), "status", t2.getStatusString())
if not ok2: bad.append("placed feature")

print(("REPRODUCED: thickness fails in " + ", ".join(bad)) if bad else "NOT_REPRODUCED: both thickness cases are valid")
