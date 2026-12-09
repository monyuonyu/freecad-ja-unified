# Issue 31358: an Additive Loft through three circle-segment sections comes out twisted
# (about half the volume, self-intersecting) for some middle-section sizes.
# Opens the reporter's file, recomputes, and reports the loft's volume and validity; Gspohu measured
# 1998 mm3 (twisted) against about 4100 mm3 when the middle section is moved out to 24-25 mm.
import FreeCAD as App, os
doc = App.openDocument(os.path.join(os.environ["TRIAGE_DL"], "31358", "Additive Loft Failure Test.FCStd"))
doc.recompute()
lofts = [o for o in doc.Objects if o.TypeId == "PartDesign::AdditiveLoft"]
bad = False
for o in lofts:
    s = o.Shape
    ok = s.isValid()
    chk = ""
    try:
        s.check(True)
    except Exception as e:
        chk = str(e).splitlines()[0][:120]
    print(o.Name, o.Label, "vol %.1f" % s.Volume, "valid", ok, "selfint" if chk else "", chk,
          "sections", [x[0].Name for x in o.Sections], o.Profile[0].Name if o.Profile else None)
    if s.Volume < 3000 or not ok or chk:
        bad = True
print(("REPRODUCED" if bad else "NOT_REPRODUCED") + " (%d lofts)" % len(lofts))
