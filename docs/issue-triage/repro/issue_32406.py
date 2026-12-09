# Issue 32406 (the part left after the crash went away): the first thread size of a profile
# (M1x0.25 for ISO metric) cannot be kept from the Hole task panel. Hole::updateDiameterParam()
# only updates ThreadDiameter when ThreadSize > 0, so after choosing index 0 the diameter stays at
# the old size; writing ThreadType again (the task panel does this on OK) runs
# findClosestDesignation() on that stale diameter and jumps back to the previous size.
import FreeCAD, Part
doc = FreeCAD.newDocument("t")
body = doc.addObject("PartDesign::Body", "Body")
box = doc.addObject("PartDesign::AdditiveBox", "Box"); body.addObject(box)
doc.recompute()
sk = doc.addObject("Sketcher::SketchObject", "Sketch"); body.addObject(sk)
sk.AttachmentSupport = [(box, "Face6")]; sk.MapMode = "FlatFace"
sk.addGeometry(Part.Circle(FreeCAD.Vector(5, 5, 0), FreeCAD.Vector(0, 0, 1), 0.5))
hole = doc.addObject("PartDesign::Hole", "Hole"); body.addObject(hole)
hole.Profile = sk
doc.recompute()
hole.Threaded = True
hole.ThreadType = "ISOMetricProfile"
hole.ThreadSize = "M1.2x0.25"
hole.ThreadSize = "M1x0.25"
print("after choosing M1: ThreadSize", hole.ThreadSize, "ThreadDiameter", hole.ThreadDiameter.Value)
hole.ThreadType = "ISOMetricProfile"   # what the task panel writes back on OK
doc.recompute()
print("after rewriting ThreadType: ThreadSize", hole.ThreadSize, "ThreadDiameter", hole.ThreadDiameter.Value)
if hole.ThreadSize != "M1x0.25":
    print("REPRODUCED (M1x0.25 jumped back to %s)" % hole.ThreadSize)
else:
    print("NOT_REPRODUCED")
