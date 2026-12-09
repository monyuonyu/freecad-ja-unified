# Issue 18047: Cut of Box and Extrude001 (extrusion of Offset2D with Fill) fails with a fatal boolean error.
import os
import FreeCAD
doc = FreeCAD.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b42/18047/boolean-problem.FCStd")
doc.recompute()
for o in doc.Objects: print(o.Name, o.TypeId, o.isValid())
ext = doc.getObject("Extrude001"); box = doc.getObject("Box")
print("Extrude001 valid shape:", ext.Shape.isValid(), "solids", len(ext.Shape.Solids))
cut = doc.addObject("Part::Cut", "TestCut"); cut.Base = box; cut.Tool = ext
doc.recompute()
print("cut status:", cut.getStatusString(), "valid", cut.isValid(), "shape valid", (not cut.Shape.isNull()) and cut.Shape.isValid())
ok = cut.isValid() and not cut.Shape.isNull() and cut.Shape.isValid() and abs(cut.Shape.Volume - (box.Shape.Volume - box.Shape.common(ext.Shape).Volume)) < 1e-3
if ok:
    print("NOT_REPRODUCED: cut volume", cut.Shape.Volume, "box", box.Shape.Volume)
else:
    print("REPRODUCED:", cut.getStatusString())
