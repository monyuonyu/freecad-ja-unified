# Issue 34054 (PR 34211): Body.newObject('PartDesign::Mirrored' / 'PartDesign::PolarPattern') from a
# script leaves the Body Tip on the previous feature, so the pattern is missing from the Body shape.
# Check: the reporter's script; after setting Originals the pattern must be the Tip and the Body
# volume must equal the pattern's volume.
import FreeCAD as App, Part
V = App.Vector
d = App.newDocument('A')
b = d.addObject('PartDesign::Body', 'Body')
xy = next(f for f in b.Origin.OriginFeatures if f.Role == 'XY_Plane')
yz = next(f for f in b.Origin.OriginFeatures if f.Role == 'YZ_Plane')
z = next(f for f in b.Origin.OriginFeatures if f.Role == 'Z_Axis')
s = b.newObject('Sketcher::SketchObject', 'Sketch'); s.AttachmentSupport = [(xy, '')]; s.MapMode = 'FlatFace'
p = [V(5, 0, 0), V(15, 0, 0), V(15, 10, 0), V(5, 10, 0)]
for i in range(4):
    s.addGeometry(Part.LineSegment(p[i], p[(i + 1) % 4]))
pad = b.newObject('PartDesign::Pad', 'Pad'); pad.Profile = s; pad.Length = 10
d.recompute()
bad = []
for kind, setup in (('PartDesign::Mirrored', lambda f: setattr(f, 'MirrorPlane', (yz, ['']))),
                    ('PartDesign::PolarPattern', lambda f: (setattr(f, 'Axis', (z, [''])), setattr(f, 'Occurrences', 3)))):
    f = b.newObject(kind, kind.split('::')[1]); f.Originals = [pad]; setup(f)
    d.recompute()
    print(f'{kind}: Tip = {b.Tip.Name}; feature V = {f.Shape.Volume:.0f}; Body V = {b.Shape.Volume:.0f}')
    if b.Tip != f or abs(b.Shape.Volume - f.Shape.Volume) > 1e-6:
        bad.append(kind)
    b.Tip = pad
    d.removeObject(f.Name); d.recompute()
print("REPRODUCED (Tip not moved for %s)" % bad if bad else "NOT_REPRODUCED")
