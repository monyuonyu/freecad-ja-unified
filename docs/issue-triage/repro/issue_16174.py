# Issue 16174: Pad "Up to face" -- does the Reversed option change anything?
import os
import FreeCAD
doc = FreeCAD.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b42/16174/test1.FCStd")
doc.recompute()
p = doc.getObject("Pad001")
print("Pad001 Type", p.Type, "SideType", getattr(p, "SideType", None), "Reversed", p.Reversed, "UpToFace", p.UpToFace, "valid", p.isValid())
def snap():
    doc.recompute()
    s = p.AddSubShape
    return (p.isValid(), p.getStatusString(), round(s.Volume, 4) if not s.isNull() else None, tuple(round(x, 3) for x in (s.BoundBox.ZMin, s.BoundBox.ZMax)) if not s.isNull() else None)
a = snap(); p.Reversed = not p.Reversed; b = snap()
print("Reversed=%s:" % (not p.Reversed), a); print("Reversed=%s:" % p.Reversed, b)
if a == b:
    print("REPRODUCED: Reversed has no effect on an Up-to-face pad, yet the task panel enables the checkbox")
else:
    print("NOT_REPRODUCED: Reversed changes the result")
