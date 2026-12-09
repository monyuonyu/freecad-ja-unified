# Issue 13730: Measure COM (Measure::MeasureCOM) does not update when the measured solid changes.
# Make a Part::Box, a MeasureCOM on it and a MeasureLength on one edge, change Box.Length, recompute,
# and compare CenterOfMass with the real center of the new box.
import FreeCAD, Part
import Measure  # noqa: F401
doc = FreeCAD.newDocument("i13730")
box = doc.addObject("Part::Box", "Box")
doc.recompute()
com = doc.addObject("Measure::MeasureCOM", "COM")
com.Element = (box, [""])
ln = doc.addObject("Measure::MeasureLength", "Len")
ln.Elements = [(box, "Edge9")]  # an edge along X
doc.recompute()
print("before: COM", com.CenterOfMass, "Length", ln.Length)
box.Length = 40
doc.recompute()
real = box.Shape.Solids[0].CenterOfMass
print("after : COM", com.CenterOfMass, "real", real, "Length", ln.Length)
if (com.CenterOfMass - real).Length > 1e-6:
    print("REPRODUCED (MeasureCOM keeps the old center of mass after the box changed)")
else:
    print("NOT_REPRODUCED (MeasureCOM follows the change)")
