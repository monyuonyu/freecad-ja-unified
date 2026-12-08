# Issue 26853: PartDesign AdditivePipe with a whole sketch as spine fails with
# "A fatal error occurred when making the pipe" when the spine sketch also has an isolated point.
import FreeCAD as App
import Part, Sketcher

doc = App.newDocument("i26853")
body = doc.addObject("PartDesign::Body", "Body")
spine = body.newObject("Sketcher::SketchObject", "Spine")
spine.AttachmentSupport = [(body.Origin.OriginFeatures[4], "")]  # XZ plane
spine.MapMode = "FlatFace"
spine.addGeometry(Part.LineSegment(App.Vector(0, 0, 0), App.Vector(0, 30, 0)))
spine.addGeometry(Part.ArcOfCircle(Part.Circle(App.Vector(10, 30, 0), App.Vector(0, 0, 1), 10), 1.5707963 * 1, 3.14159265))
spine.addGeometry(Part.Point(App.Vector(20, 5, 0)))  # isolated point
prof = body.newObject("Sketcher::SketchObject", "Profile")
prof.AttachmentSupport = [(body.Origin.OriginFeatures[3], "")]  # XY plane
prof.MapMode = "FlatFace"
prof.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 2))
doc.recompute()
print("spine edges", len(spine.Shape.Edges), "vertexes", len(spine.Shape.Vertexes), "shape type", spine.Shape.ShapeType)
pipe = body.newObject("PartDesign::AdditivePipe", "AdditivePipe")
pipe.Profile = prof
pipe.Spine = (spine, [])
doc.recompute()
first_failed = "Invalid" in pipe.State
print("pipe state", pipe.State, "valid", pipe.Shape.isValid() if not pipe.Shape.isNull() else None,
      "volume", round(pipe.Shape.Volume, 3) if not pipe.Shape.isNull() else 0)
# control: same spine without the point
spine.delGeometry(2)
pipe.touch()
doc.recompute()
print("without point: pipe state", pipe.State, "volume", round(pipe.Shape.Volume, 3) if not pipe.Shape.isNull() else 0)
ok_without = "Invalid" not in pipe.State
print("REPRODUCED pipe fails only because of the isolated point" if ok_without and first_failed else "NOT_REPRODUCED")
