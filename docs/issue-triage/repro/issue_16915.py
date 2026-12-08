# Issue 16915: two crossing AdditivePipes with seams meeting + AdditiveCone on XZ -> invalid shape
import FreeCAD as App, Part, Sketcher, math
def circle(sk, r=1):
    sk.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), r), False)
doc = App.newDocument("T")
body = doc.addObject('PartDesign::Body', 'Body')
p1 = body.newObject('Sketcher::SketchObject', 'ProfileSketch'); circle(p1); doc.recompute()
s1 = body.newObject('Sketcher::SketchObject', 'SpineSketch'); s1.MapMode = 'FlatFace'
s1.AttachmentSupport = (body.Origin.getObject('XZ_Plane') if hasattr(body.Origin, 'getObject') else [o for o in body.Origin.OriginFeatures if o.Role == 'XZ_Plane'][0], [''])
doc.recompute()
s1.addGeometry(Part.LineSegment(App.Vector(0, -10, 0), App.Vector(0, 10, 0)), False)
s1.addConstraint(Sketcher.Constraint('PointOnObject', 0, 2, -2)); s1.addConstraint(Sketcher.Constraint('PointOnObject', 0, 1, -2))
s1.addConstraint(Sketcher.Constraint('DistanceY', 0, 1, 0, 2, 20)); s1.addConstraint(Sketcher.Constraint('DistanceY', 0, 1, -1, 1, 10))
doc.recompute()
org = {o.Role: o for o in body.Origin.OriginFeatures}
s1.AttachmentSupport = (org['XZ_Plane'], [''])
p2 = body.newObject('Sketcher::SketchObject', 'ProfileSketch2'); p2.MapMode = 'FlatFace'; p2.AttachmentSupport = (org['YZ_Plane'], [''])
p2.AttachmentOffset = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), 90)); circle(p2)
s2 = body.newObject('Sketcher::SketchObject', 'SpineSketch2'); s2.MapMode = 'FlatFace'; s2.AttachmentSupport = (org['XZ_Plane'], [''])
doc.recompute()
s2.addGeometry(Part.LineSegment(App.Vector(-10, 0, 0), App.Vector(10, 0, 0)), False)
s2.addConstraint(Sketcher.Constraint('PointOnObject', 0, 2, -1)); s2.addConstraint(Sketcher.Constraint('PointOnObject', 0, 1, -1))
s2.addConstraint(Sketcher.Constraint('DistanceX', 0, 1, 0, 2, 20)); s2.addConstraint(Sketcher.Constraint('DistanceX', 0, 1, -1, 1, 10))
doc.recompute()
a1 = body.newObject("PartDesign::AdditivePipe", "AdditivePipe"); a1.Profile = p1; a1.Spine = s1; doc.recompute()
print("pipe1 vol", a1.Shape.Volume, "expect", math.pi * 20, flush=True)
a2 = body.newObject("PartDesign::AdditivePipe", "AdditivePipe2"); a2.Profile = p2; a2.Spine = s2; doc.recompute()
print("pipe2 vol", a2.Shape.Volume, "valid", a2.Shape.isValid(), a2.State, flush=True)
c = body.newObject("PartDesign::AdditiveCone", "AdditiveCone"); c.Radius1 = 1.5; c.Radius2 = 3; c.Height = 4
c.AttachmentSupport = [(org['XZ_Plane'], '')]; c.MapMode = 'FlatFace'; doc.recompute()
v = c.Shape.isValid() if not c.Shape.isNull() else None
print("cone state", c.State, "valid", v, "solids", len(c.Shape.Solids), "vol", c.Shape.Volume if not c.Shape.isNull() else None, flush=True)
p2.AttachmentOffset = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(0, 0, 1), 91)); doc.recompute()
print("with 91 deg workaround: valid", c.Shape.isValid(), c.State, len(c.Shape.Solids), flush=True)
if v is not True or "Invalid" in c.State or len(c.Shape.Solids) != 1:
    print("REPRODUCED: cone on crossed pipes gives invalid/broken shape")
else:
    print("NOT_REPRODUCED: result valid single solid")
