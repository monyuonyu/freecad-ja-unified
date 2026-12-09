# Issue 16365: Cut002 ("left pipe" minus "mid cut001") leaves the pipe whole instead of removing a chunk.
import os
import FreeCAD
doc = FreeCAD.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/dl/b42/16365/lampshde.FCStd")
doc.recompute()
bad = [(o.Name, o.getStatusString()) for o in doc.Objects if not o.isValid()]
print("invalid:", bad)
c = doc.getObject("Cut002")
print("Cut002 label", c.Label, "Base", c.Base.Label, "Tool", c.Tool.Label)
b, t, r = c.Base.Shape, c.Tool.Shape, c.Shape
common = b.common(t)
print("base vol %.3f tool vol %.3f common vol %.3f result vol %.3f valid %s solids %d" % (b.Volume, t.Volume, common.Volume, r.Volume, r.isValid(), len(r.Solids)))
print("base valid", b.isValid(), "tool valid", t.isValid())
exp = b.Volume - common.Volume
if common.Volume > 1e-3 and abs(r.Volume - exp) > 1e-3 * max(1, b.Volume):
    print("REPRODUCED: cut result volume %.3f, expected %.3f" % (r.Volume, exp))
elif common.Volume <= 1e-3:
    print("UNCLEAR: common is empty (%.3f)" % common.Volume)
else:
    print("NOT_REPRODUCED: cut volume as expected")
# second case from the reporter: Common "top of left pipe" gave an invalid compound
for o in doc.Objects:
    if o.TypeId in ("Part::Common", "Part::MultiCommon", "Part::Cut", "Part::Fuse", "Part::MultiFuse"):
        sh = o.Shape
        print("  %s (%s) %s valid=%s null=%s solids=%d vol=%.3f" % (o.Name, o.Label, o.TypeId, sh.isValid() if not sh.isNull() else None, sh.isNull(), len(sh.Solids), sh.Volume if not sh.isNull() else 0))
