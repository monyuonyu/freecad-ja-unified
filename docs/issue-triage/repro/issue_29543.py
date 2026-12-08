# Issue 29543: Face.cutHoles with a hole wire oriented like the outer wire gives an invalid face
import FreeCAD as App
import Part
outer = [App.Vector(0, 0, 0), App.Vector(30, 0, 0), App.Vector(30, 20, 0), App.Vector(0, 20, 0)]
inner = [App.Vector(5, 5, 0), App.Vector(25, 5, 0), App.Vector(25, 15, 0), App.Vector(5, 15, 0)]
bad = []
for o in (outer, outer[::-1]):
    for i in (inner, inner[::-1]):
        face = Part.Face(Part.makePolygon(o + [o[0]]))
        face.cutHoles([Part.makePolygon(i + [i[0]])])
        print("valid", face.isValid(), "area", round(face.Area, 6))
        if not face.isValid() or abs(face.Area - 400.0) > 1e-6:
            bad.append((face.isValid(), round(face.Area, 6)))
print("REPRODUCED %r" % bad if bad else "NOT_REPRODUCED")
