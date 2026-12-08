# Issue 22618: attaching to an axis of an LCS nested in a Part ignores the LCS placement
import FreeCAD, Part
doc = FreeCAD.newDocument()
part = doc.addObject("App::Part", "Part")
part.Placement.Base = FreeCAD.Vector(100, 0, 0)
lcs = doc.addObject("Part::LocalCoordinateSystem", "LCS")
part.addObject(lcs)
lcs.Placement.Base = FreeCAD.Vector(0, 50, 7)
line = doc.addObject("Part::Line", "Line")
line.X2 = line.Z2 = 0; line.Y2 = 10
part.addObject(line)
line.Placement.Base = FreeCAD.Vector(0, 50, 7)
doc.recompute()
axis = [o for o in lcs.OriginFeatures if o.Role == "Y_Axis"][0]
def attached(support):
    f = doc.addObject("Part::Feature", "Attached")
    f.addExtension("Part::AttachExtensionPython")
    f.AttachmentSupport = support
    f.MapMode = "NormalToEdge"
    doc.recompute()
    return f.Placement
onLine = attached([(part, "Line.Edge1")])
onAxis = attached([(part, "%s.%s." % (lcs.Name, axis.Name))])
print("on line:", onLine.Base, " on LCS axis:", onAxis.Base)
if onAxis.isSame(onLine, 1e-7):
    print("NOT_REPRODUCED: axis of nested LCS gives the same placement as the line")
else:
    print("REPRODUCED: attachment to nested LCS axis ignores the LCS placement")
