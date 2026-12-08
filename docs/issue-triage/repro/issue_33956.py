# Issue 33956: PartDesign Chamfer on a padded profile with a hole fails (chamfer made before the hole
# works). Check: recompute the reporter's file; the Chamfer must be valid, a solid, and remove material.
import os, FreeCAD
doc = FreeCAD.openDocument(os.environ["TRIAGE_DL"] + "/33956/ERROR.FCStd")
for o in doc.Objects:
    o.touch()
doc.recompute()
pad, ch = doc.Pad001, doc.Chamfer001
print("Chamfer type", ch.ChamferType, "size", ch.Size, getattr(ch, "Size2", None), "edges", ch.Base[1] if ch.Base else None)
print("Pad valid", pad.isValid(), "vol %.4f" % pad.Shape.Volume, "faces", len(pad.Shape.Faces))
sh = ch.Shape
print("Chamfer state", ch.State, "valid", ch.isValid(), "null", sh.isNull())
if not sh.isNull():
    print("Chamfer shapeValid", sh.isValid(), "solids", len(sh.Solids), "vol %.4f" % sh.Volume, "faces", len(sh.Faces))
ok = ch.isValid() and not sh.isNull() and sh.isValid() and len(sh.Solids) == 1 and sh.Volume < pad.Shape.Volume - 1e-6 and len(sh.Faces) > len(pad.Shape.Faces)
print(("NOT_REPRODUCED: chamfer valid" if ok else "REPRODUCED: chamfer failed or invalid"))
