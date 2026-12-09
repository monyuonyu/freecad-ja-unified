# Issue 16782: in the attached file, PartDesign Chamfer on Pad077 gives a shape that is not a closed solid
# (a hole in the side face). Recompute the Chamfer and check the result: solid count, validity, closed shell.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "16782", "ChamferProblem.FCStd"))
doc.recompute()
ch = doc.getObject("Chamfer")
print("Chamfer state", ch.State, "Base", ch.Base[0].Name if ch.Base else None, "edges", ch.Base[1] if ch.Base else None)
print("Size", ch.Size, "ChamferType", getattr(ch, "ChamferType", None))
s = ch.Shape
base = ch.Base[0].Shape
print("base: solids", len(base.Solids), "valid", base.isValid(), "volume %.3f" % base.Volume)
print("chamfer: type", s.ShapeType, "solids", len(s.Solids), "shells", len(s.Shells), "faces", len(s.Faces), "valid", s.isValid())
closed = all(sh.isClosed() for sh in s.Shells) if s.Shells else False
free = [e for e in s.Edges if len(s.ancestorsOfType(e, __import__("Part").Face)) < 2]
print("shells closed", closed, "free edges", len(free), "volume %.3f" % (s.Volume if s.Solids else 0))
bad = (not s.isValid()) or (not closed) or len(free) > 0 or len(s.Solids) != 1
print("REPRODUCED (chamfer result is not a closed valid solid)" if bad else "NOT_REPRODUCED (chamfer result is a closed valid solid)")
