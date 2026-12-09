# Issue 24530: Sketch002 is attached to Pad001.Face11, a top face lying inside (coplanar with)
# a larger face. Increasing the first Pad's length breaks the reference.
import os
import FreeCAD as App
d = App.openDocument(os.environ.get("TRIAGE_PILOT", ".") + "/b2_0/dl/24530/x_bug1/bug1.FCStd")
for o in d.Objects: o.touch()
d.recompute()
before = [(o.Name, o.getStatusString()) for o in d.Objects if not o.isValid()]
print("after full recompute, invalid:", before, " Sketch002 support:", d.Sketch002.AttachmentSupport[0][1])
print("Pad001 side type:", getattr(d.Pad001, "SideType", "?"), "Length", d.Pad001.Length)
bad = None
for L in (12, 15, 20, 30):
    d.Pad.Length = L
    d.recompute()
    inv = [(o.Name, o.getStatusString()) for o in d.Objects if not o.isValid()]
    print("Pad.Length=%g: invalid=%s Sketch002 support=%s" % (L, inv, d.Sketch002.AttachmentSupport[0][1]))
    if inv and bad is None: bad = (L, inv)
if before:
    print("UNCLEAR: model already broken before the change")
elif bad:
    print("REPRODUCED: reference breaks at Pad.Length=%g: %s" % bad)
else:
    print("NOT_REPRODUCED: Sketch002 stays attached for all tried lengths")
